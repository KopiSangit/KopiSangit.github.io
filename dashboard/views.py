from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction
from django.db.models import Max
from django import forms
from django.core.files.storage import default_storage
from django.core.validators import FileExtensionValidator
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import capfirst
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_POST

from site_content import views as site_views
from site_content.content import stage_link
from site_content.models import LINK_NAME_WARNING, ContactDetails, PublishLog

from . import publish as publisher
from . import translate as translation
from .fields import RupiahField, show_rupiah
from .preview import can_use_dashboard
from .sections import LIST, PARTS, SINGLE

LANGS = settings.SITE_LANGUAGES

staff_member_required = user_passes_test(can_use_dashboard, login_url="dashboard:login")


def _lang(request):
    code = request.GET.get("lang") or request.POST.get("lang") or LANGS[0][0]
    if code not in dict(LANGS):
        raise Http404("Unknown language")
    return code


def _cfg(table, section):
    if section not in table:
        raise Http404("Unknown section")
    return table[section]


def _set_accept(form, field):
    for validator in form._meta.model._meta.get_field(field.name).validators:
        if isinstance(validator, FileExtensionValidator):
            field.field.widget.attrs.setdefault("accept", ",".join(f".{ext}" for ext in validator.allowed_extensions))


def _groups(form):
    groups = {"Details": [], "Photo and video": [], "Visibility": []}
    for field in form:
        widget = field.field.widget
        if isinstance(widget, forms.FileInput):
            _set_accept(form, field)
            groups["Photo and video"].append(field)
        elif isinstance(widget, forms.CheckboxInput):
            groups["Visibility"].append(field)
        else:
            groups["Details"].append(field)
    return [(title, fields) for title, fields in groups.items() if fields]


def _auto_publish(request):
    return publisher.publish(request.user) if settings.AUTO_PUBLISH else None


def _after_save(request):
    published = _auto_publish(request)
    if published:
        ok, msg = published
        (messages.success if ok else messages.error)(request, msg)
    else:
        messages.info(request, "Saved. Press Publish when you are ready to update the live site.")


def _siblings(cfg, obj):
    others = cfg["model"].objects.exclude(language=obj.language)
    if hasattr(obj, "order"):
        others = others.filter(order=obj.order)
    return others


def _sync_shared(cfg, obj):
    shared = cfg.get("shared")
    if not shared:
        return
    model = cfg["model"]
    values = {f: model._meta.get_field(f).get_prep_value(getattr(obj, f)) for f in shared}
    _siblings(cfg, obj).update(**values, updated_at=timezone.now())


def _record_hand_edits(cfg, form, obj):
    if obj.language != translation.SOURCE:
        fields = translation.text_fields(cfg)
        translation.mark_hand_edited(obj, [f for f in form.changed_data if f in fields])


def _save_translation(model, obj, fields, texts):
    values, skipped = {}, []
    for f, text in zip(fields, texts):
        limit = model._meta.get_field(f).max_length
        if limit and len(text) > limit:
            skipped.append(f)
        else:
            values[f] = text
    if values:
        model.objects.filter(pk=obj.pk).update(**values, updated_at=timezone.now())
    return list(values), skipped


def _hand_labels(cfg, obj):
    if obj is None or not obj.pk or obj.language == translation.SOURCE:
        return []
    hand = translation.hand_edited(obj)
    return [capfirst(cfg["model"]._meta.get_field(f).verbose_name) for f in translation.text_fields(cfg) if f in hand]


def _translate_context(cfg, obj):
    can = bool(obj is not None and obj.pk and obj.language != translation.SOURCE and not cfg.get("parent"))
    return {"can_translate": can, "hand_labels": _hand_labels(cfg, obj) if can else []}


def _translate_from_source(request, cfg, obj):
    if obj.language == translation.SOURCE or cfg.get("parent"):
        raise Http404("Nothing to translate")
    model = cfg["model"]
    source = model.objects.filter(language=translation.SOURCE)
    if hasattr(obj, "order"):
        source = source.filter(order=obj.order)
    source = source.first()
    if source is None:
        messages.error(request, "There is no English version of this to translate from.")
        return
    fields = translation.text_fields(cfg)
    try:
        texts = translation.translate([getattr(source, f) for f in fields], obj.language)
    except translation.TranslationError as e:
        messages.error(request, f"Nothing was changed. {e}")
        return
    saved, skipped = _save_translation(model, obj, fields, texts)
    translation.clear_hand_edited(obj, saved)
    messages.success(request, "Translated from English. Please read it through and correct anything that sounds wrong.")
    if skipped:
        labels = ", ".join(capfirst(model._meta.get_field(f).verbose_name) for f in skipped)
        messages.warning(request, f"The translation was too long for: {labels}. Those kept their old text.")
    _after_save(request)


def _after_form_save(request, cfg, form, obj):
    with transaction.atomic():
        _sync_shared(cfg, obj)
        _record_hand_edits(cfg, form, obj)
    _translate_changes(request, cfg, form, obj)


def _translate_changes(request, cfg, form, obj):
    if obj.language != translation.SOURCE or cfg.get("parent"):
        return
    fields = [f for f in translation.text_fields(cfg) if f in form.changed_data]
    if not fields:
        return
    model, codes, names = cfg["model"], [c for c, _ in LANGS], dict(LANGS)
    label = lambda f: capfirst(model._meta.get_field(f).verbose_name)
    done, kept, too_long = [], [], []
    for other in sorted(_siblings(cfg, obj), key=lambda o: codes.index(o.language)):
        hand = translation.hand_edited(other)
        kept += [f"{names[other.language]}: {label(f)}" for f in fields if f in hand]
        todo = [f for f in fields if f not in hand]
        if not todo:
            continue
        try:
            texts = translation.translate([getattr(obj, f) for f in todo], other.language)
        except translation.TranslationError as e:
            messages.warning(request, f"Not translated into {names[other.language]} or the languages after it. {e}")
            break
        saved, skipped = _save_translation(model, other, todo, texts)
        too_long += [f"{names[other.language]}: {label(f)}" for f in skipped]
        if saved:
            done.append(names[other.language])
    if done:
        messages.success(request, f"Translated into {', '.join(done)}.")
    if kept:
        messages.info(request, f"Not translated, because they were corrected by hand: {'; '.join(kept)}.")
    if too_long:
        messages.warning(request, f"The translation was too long for: {'; '.join(too_long)}. Please shorten it by hand.")


def _renumber(model, scope):
    for i, obj in enumerate(model.objects.filter(**scope).order_by("order", "id"), start=1):
        if obj.order != i:
            model.objects.filter(pk=obj.pk).update(order=i)


def _parent(cfg, request=None, obj=None):
    p = cfg.get("parent")
    if not p:
        return None
    if obj is not None:
        return getattr(obj, p["field"])
    pk = request.GET.get("parent") or request.POST.get("parent") or ""
    if not pk.isdigit():
        raise Http404("Missing parent")
    return get_object_or_404(p["model"], pk=pk)


def _scope(cfg, lang, parent):
    scope = {"language": lang}
    if parent is not None:
        scope[cfg["parent"]["field"]] = parent
    return scope


def _list_url(section, lang, parent):
    url = f"{reverse('dashboard:list', args=[section])}?lang={lang}"
    return f"{url}&parent={parent.pk}" if parent is not None else url


def _form_class(model, cfg):
    prices = {name: RupiahField for name in cfg.get("prices", ())}
    return modelform_factory(model, fields=cfg["fields"], field_classes=prices)


def _add_warnings(form, cfg):
    for name, text in cfg.get("warnings", {}).items():
        if name in form.fields:
            form.fields[name].warning = text
    return form


def _single_form(cfg, lang, data=None, files=None):
    model = cfg["model"]
    instance = model.objects.filter(language=lang).first() or model(language=lang)
    return _form_class(model, cfg)(data, files, instance=instance)


def _save_single(form, lang):
    obj = form.save(commit=False)
    obj.language = lang
    obj.save()
    return obj


def _item_form(cfg, obj, parent, lang, data=None, files=None):
    instance = obj
    if obj is None:
        model = cfg["model"]
        scope = _scope(cfg, lang, parent)
        instance = model(**scope)
        instance.order = (model.objects.filter(**scope).aggregate(m=Max("order"))["m"] or 0) + 1
    return _add_warnings(_form_class(cfg["model"], cfg)(data, files, instance=instance), cfg)


def _link_change_warning(cfg, old_link, item):
    if old_link and stage_link(item) != old_link:
        return f"You changed the link name. {LINK_NAME_WARNING} New link: {stage_link(item)}"
    return ""


def _delete_item(cfg, obj):
    lang, parent = obj.language, _parent(cfg, obj=obj)
    with transaction.atomic():
        translation.clear_hand_edited(obj)
        obj.delete()
        _renumber(cfg["model"], _scope(cfg, lang, parent))


def _move_item(cfg, obj, direction):
    model = cfg["model"]
    scope = _scope(cfg, obj.language, _parent(cfg, obj=obj))
    with transaction.atomic():
        _renumber(model, scope)
        obj.refresh_from_db()
        target = obj.order - 1 if direction == "up" else obj.order + 1
        other = model.objects.filter(order=target, **scope).first()
        if other:
            model.objects.filter(pk=other.pk).update(order=obj.order)
            model.objects.filter(pk=obj.pk).update(order=target)
            model.objects.filter(pk=obj.pk).first().save()


CONTACT_FIELDS = [
    "whatsapp_number", "whatsapp_display", "email", "instagram_handle",
    "location_name", "location_address", "maps_link", "maps_embed", "google_review_url",
    "quiz_whatsapp_message",
]


def _contact_form(data=None):
    instance = ContactDetails.objects.filter(pk=1).first() or ContactDetails(pk=1)
    return modelform_factory(ContactDetails, fields=CONTACT_FIELDS)(data, instance=instance)


def _save_contact(form):
    details = form.save(commit=False)
    details.pk = 1
    details.save()


def _link_name_mismatches(model, lang):
    names = {}
    for order, code, slug in model.objects.values_list("order", "language", "slug"):
        names.setdefault(order, {})[code] = slug
    notes = []
    for order, by_lang in sorted(names.items()):
        if lang in by_lang and len(set(by_lang.values())) > 1:
            others = ", ".join(f"{code.upper()}: {slug}" for code, slug in sorted(by_lang.items()) if code != lang)
            notes.append(f"Step {order:02d} has a different link name in other languages ({others}). "
                         f"Its QR codes will differ per language; give it the same link name in every "
                         f"language if you want one QR code for all.")
    return notes


def _cell(obj, name, cfg):
    if name in cfg.get("prices", ()):
        return show_rupiah(getattr(obj, name))
    display = getattr(obj, f"get_{name}_display", None)
    return display() if display else getattr(obj, name)


@staff_member_required
def home(request):
    counts = []
    for slug, cfg in LIST.items():
        per_lang = {code: cfg["model"].objects.filter(language=code).count() for code, _ in LANGS}
        link = cfg["parent"]["section"] if cfg.get("parent") else slug
        counts.append({"slug": link, "title": cfg["title"], "per_lang": per_lang})
    missing = [
        f"{cfg['title']} ({code.upper()})"
        for cfg in SINGLE.values() for code, _ in LANGS
        if not cfg["model"].objects.filter(language=code).exists()
    ]
    return render(request, "dashboard/home.html", {
        "counts": counts,
        "missing": missing,
        "unpublished": publisher.has_unpublished_changes(),
        "last_publish": publisher.last_publish(),
        "site_url": settings.SITE_URL,
    })


@staff_member_required
def single(request, section):
    cfg = _cfg(SINGLE, section)
    lang = _lang(request)
    form = _single_form(cfg, lang, request.POST or None, request.FILES or None)
    instance = form.instance
    if request.method == "POST" and form.is_valid():
        obj = _save_single(form, lang)
        _after_form_save(request, cfg, form, obj)
        _after_save(request)
        return redirect(f"{reverse('dashboard:single', args=[section])}?lang={lang}")
    return render(request, "dashboard/single.html", {
        "cfg": cfg, "section": section, "form": form, "lang": lang, "instance": instance,
        "groups": _groups(form),
        **_translate_context(cfg, instance),
    })


@staff_member_required
@require_POST
def single_translate(request, section):
    cfg = _cfg(SINGLE, section)
    lang = _lang(request)
    obj = get_object_or_404(cfg["model"], language=lang)
    _translate_from_source(request, cfg, obj)
    return redirect(f"{reverse('dashboard:single', args=[section])}?lang={lang}")


@staff_member_required
def list_view(request, section):
    cfg = _cfg(LIST, section)
    if cfg.get("parent") and not request.GET.get("parent"):
        return redirect("dashboard:list", cfg["parent"]["section"])
    parent = _parent(cfg, request)
    lang = parent.language if parent is not None else _lang(request)
    items = cfg["model"].objects.filter(**_scope(cfg, lang, parent)).order_by("order", "id")
    child = cfg.get("child")
    names = {f.name: str(f.verbose_name) for f in cfg["model"]._meta.fields}
    columns = [names.get(c, c.replace("_", " ")) for c in cfg["columns"]]
    rows = [{
        "obj": obj,
        "cells": [(_cell(obj, c, cfg), label) for c, label in zip(cfg["columns"], columns)],
        "child_count": getattr(obj, child["related"]).count() if child else None,
        "link": stage_link(obj) if cfg.get("links") else "",
    } for obj in items]
    return render(request, "dashboard/list.html", {
        "cfg": cfg, "section": section, "lang": lang, "rows": rows, "columns": columns,
        "image_cols": [i for i, c in enumerate(cfg["columns"]) if c == "image"],
        "link_notes": _link_name_mismatches(cfg["model"], lang) if cfg.get("links") else [],
        "parent": parent,
        "parent_url": _list_url(cfg["parent"]["section"], lang, None) if parent is not None else "",
    })


@staff_member_required
def item_edit(request, section, pk=None):
    cfg = _cfg(LIST, section)
    model = cfg["model"]
    obj = get_object_or_404(model, pk=pk) if pk else None
    parent = _parent(cfg, obj=obj) if obj else _parent(cfg, request)
    lang = obj.language if obj else (parent.language if parent is not None else _lang(request))
    old_link = stage_link(obj) if obj and cfg.get("links") else ""
    form = _item_form(cfg, obj, parent, lang, request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        _after_form_save(request, cfg, form, item)
        _after_save(request)
        warning = _link_change_warning(cfg, old_link, item)
        if warning:
            messages.warning(request, warning)
        return redirect(_list_url(section, lang, parent))
    return render(request, "dashboard/item_form.html", {
        "cfg": cfg, "section": section, "form": form, "lang": lang, "obj": obj,
        "parent": parent, "back_url": _list_url(section, lang, parent), "groups": _groups(form),
        **_translate_context(cfg, obj),
    })


@staff_member_required
@require_POST
def item_translate(request, section, pk):
    cfg = _cfg(LIST, section)
    obj = get_object_or_404(cfg["model"], pk=pk)
    _translate_from_source(request, cfg, obj)
    return redirect("dashboard:item_edit", section, pk)


@staff_member_required
@require_POST
def item_delete(request, section, pk):
    cfg = _cfg(LIST, section)
    obj = get_object_or_404(cfg["model"], pk=pk)
    lang, parent = obj.language, _parent(cfg, obj=obj)
    _delete_item(cfg, obj)
    messages.success(request, f"Deleted the {cfg['item']}.")
    _after_save(request)
    return redirect(_list_url(section, lang, parent))


@staff_member_required
@require_POST
def item_move(request, section, pk, direction):
    cfg = _cfg(LIST, section)
    obj = get_object_or_404(cfg["model"], pk=pk)
    _move_item(cfg, obj, direction)
    return redirect(_list_url(section, obj.language, _parent(cfg, obj=obj)))


@staff_member_required
def contact(request):
    form = _contact_form(request.POST or None)
    if request.method == "POST" and form.is_valid():
        _save_contact(form)
        _after_save(request)
        return redirect("dashboard:contact")
    return render(request, "dashboard/contact.html", {"form": form, "groups": _groups(form)})


@staff_member_required
def publish_page(request):
    if request.method == "POST":
        ok, msg = publisher.publish(request.user)
        (messages.success if ok else messages.error)(request, msg)
        return redirect("dashboard:publish")
    return render(request, "dashboard/publish.html", {
        "unpublished": publisher.has_unpublished_changes(),
        "logs": PublishLog.objects.all()[:15],
        "auto": settings.AUTO_PUBLISH,
    })



PREVIEW_PAGES = {"": site_views.home, "products": site_views.products, "activities": site_views.activities}


@xframe_options_sameorigin
@staff_member_required
def preview(request, lang=None, page=""):
    request.preview = True
    if request.GET.get("edit") == "1":
        request.preview_edit = [{"part": key, "title": cfg["title"], "selector": cfg["selector"]}
                                for key, cfg in PARTS.items()]
    return PREVIEW_PAGES[page](request, lang)


def preview_file(request, path, folder):
    if folder == "MEDIA_URL":
        return redirect(default_storage.url(path))
    query = request.META.get("QUERY_STRING")
    return redirect("/" + settings.STATIC_URL.lstrip("/") + path + (f"?{query}" if query else ""))
