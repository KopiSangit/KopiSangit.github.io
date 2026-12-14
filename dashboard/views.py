"""
Dashboard (the owner's content editor). Every page needs a logged-in staff user.

Pages: overview, one form per SINGLE section, list + add/edit/delete/reorder
per LIST section, contact details (read-only, from .env), publish, account.
"""
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction
from django.db.models import Max
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from site_content.models import PublishLog

from . import publish as publisher
from .sections import LIST, SINGLE

LANGS = settings.SITE_LANGUAGES

staff_member_required = user_passes_test(lambda u: u.is_active and u.is_staff, login_url="dashboard:login")


def _lang(request):
    code = request.GET.get("lang") or request.POST.get("lang") or LANGS[0][0]
    if code not in dict(LANGS):
        raise Http404("Unknown language")
    return code


def _cfg(table, section):
    if section not in table:
        raise Http404("Unknown section")
    return table[section]


def _after_save(request):
    """Shown after every change; publishes straight away when AUTO_PUBLISH is on."""
    if settings.AUTO_PUBLISH:
        ok, msg = publisher.publish(request.user)
        (messages.success if ok else messages.error)(request, msg)
    else:
        messages.info(request, "Saved. Press Publish when you are ready to update the live site.")


def _renumber(model, scope):
    for i, obj in enumerate(model.objects.filter(**scope).order_by("order", "id"), start=1):
        if obj.order != i:
            model.objects.filter(pk=obj.pk).update(order=i)


def _parent(cfg, request=None, obj=None):
    """For a child section (stage cards): the parent record the list belongs to."""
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
    """Which records share one list (and one numbering)."""
    scope = {"language": lang}
    if parent is not None:
        scope[cfg["parent"]["field"]] = parent
    return scope


def _list_url(section, lang, parent):
    url = f"{reverse('dashboard:list', args=[section])}?lang={lang}"
    return f"{url}&parent={parent.pk}" if parent is not None else url


def _cell(obj, name):
    display = getattr(obj, f"get_{name}_display", None)  # choice fields show their label
    return display() if display else getattr(obj, name)


# ------------------------------------------------------------------ overview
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
        "github_mode": publisher.github_configured(),
        "site_url": settings.SITE_URL,
    })


# ------------------------------------------------------------------ one record per language
@staff_member_required
def single(request, section):
    cfg = _cfg(SINGLE, section)
    lang = _lang(request)
    model = cfg["model"]
    instance = model.objects.filter(language=lang).first() or model(language=lang)
    Form = modelform_factory(model, fields=cfg["fields"])
    form = Form(request.POST or None, request.FILES or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.language = lang
        obj.save()
        _after_save(request)
        return redirect(f"{reverse('dashboard:single', args=[section])}?lang={lang}")
    return render(request, "dashboard/single.html", {
        "cfg": cfg, "section": section, "form": form, "lang": lang, "instance": instance,
    })


# ------------------------------------------------------------------ ordered lists per language
@staff_member_required
def list_view(request, section):
    cfg = _cfg(LIST, section)
    if cfg.get("parent") and not request.GET.get("parent"):
        return redirect("dashboard:list", cfg["parent"]["section"])
    parent = _parent(cfg, request)
    lang = parent.language if parent is not None else _lang(request)
    items = cfg["model"].objects.filter(**_scope(cfg, lang, parent)).order_by("order", "id")
    child = cfg.get("child")
    rows = [{
        "obj": obj,
        "cells": [_cell(obj, c) for c in cfg["columns"]],
        "child_count": getattr(obj, child["related"]).count() if child else None,
    } for obj in items]
    columns = [c.replace("_", " ") for c in cfg["columns"]]
    return render(request, "dashboard/list.html", {
        "cfg": cfg, "section": section, "lang": lang, "rows": rows, "columns": columns,
        "image_cols": [i for i, c in enumerate(cfg["columns"]) if c == "image"],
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
    Form = modelform_factory(model, fields=cfg["fields"])
    form = Form(request.POST or None, request.FILES or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        if not obj:
            scope = _scope(cfg, lang, parent)
            for field, value in scope.items():
                setattr(item, field, value)
            item.order = (model.objects.filter(**scope).aggregate(m=Max("order"))["m"] or 0) + 1
        item.save()
        _after_save(request)
        return redirect(_list_url(section, lang, parent))
    return render(request, "dashboard/item_form.html", {
        "cfg": cfg, "section": section, "form": form, "lang": lang, "obj": obj,
        "parent": parent, "back_url": _list_url(section, lang, parent),
    })


@staff_member_required
@require_POST
def item_delete(request, section, pk):
    cfg = _cfg(LIST, section)
    obj = get_object_or_404(cfg["model"], pk=pk)
    lang, parent = obj.language, _parent(cfg, obj=obj)
    with transaction.atomic():
        obj.delete()
        _renumber(cfg["model"], _scope(cfg, lang, parent))
    messages.success(request, f"Deleted the {cfg['item']}.")
    _after_save(request)
    return redirect(_list_url(section, lang, parent))


@staff_member_required
@require_POST
def item_move(request, section, pk, direction):
    cfg = _cfg(LIST, section)
    model = cfg["model"]
    obj = get_object_or_404(model, pk=pk)
    parent = _parent(cfg, obj=obj)
    scope = _scope(cfg, obj.language, parent)
    with transaction.atomic():
        _renumber(model, scope)
        obj.refresh_from_db()
        target = obj.order - 1 if direction == "up" else obj.order + 1
        other = model.objects.filter(order=target, **scope).first()
        if other:
            model.objects.filter(pk=other.pk).update(order=obj.order)
            model.objects.filter(pk=obj.pk).update(order=target)
            model.objects.filter(pk=obj.pk).first().save()  # bumps updated_at
    return redirect(_list_url(section, obj.language, parent))


# ------------------------------------------------------------------ contact, publish
@staff_member_required
def contact(request):
    rows = [
        ("WhatsApp number (for links)", "WHATSAPP_NUMBER", settings.CONTACT["whatsapp_number"]),
        ("WhatsApp (shown on the page)", "WHATSAPP_DISPLAY", settings.CONTACT["whatsapp_display"]),
        ("Email", "CONTACT_EMAIL", settings.CONTACT["email"]),
        ("Instagram handle", "INSTAGRAM_HANDLE", settings.CONTACT["instagram_handle"]),
        ("Location name", "LOCATION_NAME", settings.CONTACT["location_name"]),
        ("Location address", "LOCATION_ADDRESS", settings.CONTACT["location_address"]),
        ("Google Maps link", "LOCATION_MAPS_LINK", settings.CONTACT["maps_link"]),
        ("Google Maps embed URL", "LOCATION_MAPS_EMBED_URL", settings.CONTACT["maps_embed_url"]),
        ("Google review link", "GOOGLE_REVIEW_URL", settings.CONTACT["google_review_url"]),
    ]
    return render(request, "dashboard/contact.html", {"rows": rows})


@staff_member_required
def publish_page(request):
    if request.method == "POST":
        ok, msg = publisher.publish(request.user)
        (messages.success if ok else messages.error)(request, msg)
        return redirect("dashboard:publish")
    return render(request, "dashboard/publish.html", {
        "github_mode": publisher.github_configured(),
        "repo": settings.GITHUB_REPO,
        "unpublished": publisher.has_unpublished_changes(),
        "logs": PublishLog.objects.all()[:15],
        "auto": settings.AUTO_PUBLISH,
    })
