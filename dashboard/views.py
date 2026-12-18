from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction
from django.db.models import Max
from django.core.files.storage import default_storage
from django.core.validators import FileExtensionValidator
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.clickjacking import xframe_options_sameorigin

from site_content import views as site_views
from site_content.content import stage_link
from site_content.models import LINK_NAME_WARNING, ContactDetails, PublishLog

from . import changes
from . import publish as publisher
from .fields import RupiahField
from .preview import can_use_dashboard
from .sections import PARTS, SINGLE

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


def _auto_publish(request):
    return publisher.publish(request.user) if settings.AUTO_PUBLISH else None


def _renumber(model, scope):
    for i, obj in enumerate(model.objects.filter(**scope).order_by("order", "id"), start=1):
        if obj.order != i:
            model.objects.filter(pk=obj.pk).update(order=i)


def _parent(cfg, obj):
    p = cfg.get("parent")
    return getattr(obj, p["field"]) if p else None


def _scope(cfg, lang, parent):
    scope = {"language": lang}
    if parent is not None:
        scope[cfg["parent"]["field"]] = parent
    return scope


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
    lang, parent = obj.language, _parent(cfg, obj)
    with transaction.atomic():
        obj.delete()
        _renumber(cfg["model"], _scope(cfg, lang, parent))


def _move_item(cfg, obj, direction):
    model = cfg["model"]
    scope = _scope(cfg, obj.language, _parent(cfg, obj))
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


@staff_member_required
def home(request):
    missing = [
        f"{cfg['title']} ({code.upper()})"
        for cfg in SINGLE.values() for code, _ in LANGS
        if not cfg["model"].objects.filter(language=code).exists()
    ]
    pending = changes.summary()
    return render(request, "dashboard/home.html", {
        "missing": missing,
        "changes": pending,
        "unpublished": bool(pending["count"]),
        "last_publish": publisher.last_publish(),
        "site_url": settings.SITE_URL,
    })


PUBLISH_LIMIT = 15


@staff_member_required
def publish_page(request):
    if request.method == "POST":
        ok, msg = publisher.publish(request.user)
        (messages.success if ok else messages.error)(request, msg)
        return redirect("dashboard:publish")
    pending = changes.summary(PUBLISH_LIMIT)
    return render(request, "dashboard/publish.html", {
        "changes": pending,
        "unpublished": bool(pending["count"]),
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
