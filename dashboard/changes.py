import json
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core import serializers
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.http import urlencode
from django.utils.text import capfirst

from site_content.management.commands.export_content import MODELS
from site_content.models import ContactDetails, SiteText

from .fields import show_rupiah
from .models import PublishSnapshot
from .sections import LIST, PARTS, SECTION_PARTS, SINGLE, TEXT_PARTS

LANGS = settings.SITE_LANGUAGES
IGNORED = {"id", "language", "order", "updated_at", "legacy_number", "step"}
SHORT = 60
LIMIT = 50

SECTIONS = {cfg["model"]: (slug, cfg) for table in (SINGLE, LIST) for slug, cfg in table.items()}
SECTIONS[ContactDetails] = ("contact", {"title": "Contact details"})


def current_content():
    rows = []
    for label in MODELS:
        queryset = apps.get_model(label)._default_manager.order_by("pk")
        rows += json.loads(serializers.serialize("json", queryset))
    return rows


def baseline():
    snapshot = PublishSnapshot.objects.select_related("log").first()
    if snapshot is not None:
        return snapshot.content, False
    path = Path(settings.BASE_DIR) / "content" / "content.json"
    try:
        return json.loads(path.read_text(encoding="utf-8")), True
    except (OSError, ValueError):
        return [], True


def save_snapshot(log):
    snapshot = PublishSnapshot.objects.create(log=log, content=current_content())
    PublishSnapshot.objects.exclude(pk=snapshot.pk).delete()
    return snapshot


def _short(text):
    text = " ".join(str(text).split())
    return text if len(text) <= SHORT else text[:SHORT - 1].rstrip() + "…"


def _noun(field):
    if isinstance(field, models.ImageField):
        return "photo"
    for validator in field.validators:
        if isinstance(validator, FileExtensionValidator) and "mp4" in (validator.allowed_extensions or ()):
            return "video"
    return "file"


def _show(field, value, cfg):
    if field.name in cfg.get("prices", ()):
        return show_rupiah(value) if value is not None else "empty"
    if value is None or value == "":
        return "empty"
    if isinstance(field, models.BooleanField):
        return "yes" if value else "no"
    if field.choices:
        return _short(dict(field.flatchoices).get(value, value))
    return _short(value)


def _name(model, fields):
    slug, cfg = SECTIONS[model]
    if model in (SiteText, ContactDetails) or slug in SINGLE:
        return "Page text" if model is SiteText else cfg["title"]
    if fields.get("value") and fields.get("label"):
        return _short(f"{fields['value']} {fields['label']}")
    for key in ("name", "title", "question"):
        if fields.get(key):
            return _short(fields[key])
    return capfirst(cfg.get("item", "item"))


def _part(model, field_name=None):
    if model is SiteText:
        return TEXT_PARTS.get(field_name, "header")
    return SECTION_PARTS[SECTIONS[model][0]]


def _field_lines(model, old, new):
    cfg = SECTIONS[model][1]
    item = _name(model, new)
    for field in model._meta.concrete_fields:
        if field.name in IGNORED or old.get(field.name) == new.get(field.name):
            continue
        before, after = old.get(field.name), new.get(field.name)
        line = {"part": _part(model, field.name), "item": item, "field": capfirst(field.verbose_name)}
        if isinstance(field, models.FileField):
            noun = _noun(field)
            line["text"] = f"{noun} removed" if not after else f"{noun} added" if not before else f"{noun} changed"
        else:
            line.update(old=_show(field, before, cfg), new=_show(field, after, cfg))
        yield line


def diff(base_rows, now_rows):
    lines = []
    for label in MODELS:
        model = apps.get_model(label)
        key = model._meta.label_lower
        base = {r["pk"]: r["fields"] for r in base_rows if r.get("model") == key}
        now = {r["pk"]: r["fields"] for r in now_rows if r.get("model") == key}
        found = []
        for pk, fields in now.items():
            lang = fields.get("language")
            if pk not in base:
                found.append({"part": _part(model), "lang": lang, "item": f"Added: {_name(model, fields)}"})
                continue
            for line in _field_lines(model, base[pk], fields):
                found.append({**line, "lang": lang})
        for pk, fields in base.items():
            if pk not in now:
                found.append({"part": _part(model), "lang": fields.get("language"),
                              "item": f"Removed: {_name(model, fields)}"})
        found += _orders(model, base, now, now_rows)
        lines += found
    parts, codes = list(PARTS), [None] + [code for code, _ in LANGS]
    lines.sort(key=lambda line: (parts.index(line["part"]), codes.index(line["lang"]) if line["lang"] in codes else 0))
    return lines


def _orders(model, base, now, now_rows):
    cfg = SECTIONS[model][1]
    if not any(f.name == "order" for f in model._meta.concrete_fields):
        return []
    step_model = LIST["journey"]["model"]
    steps = {r["pk"]: r["fields"] for r in now_rows if r.get("model") == step_model._meta.label_lower}
    scopes = {}
    for when, rows in (("base", base), ("now", now)):
        for pk, fields in rows.items():
            scope = (fields.get("language"), fields.get("step"))
            scopes.setdefault(scope, {"base": [], "now": []})[when].append((fields.get("order") or 0, pk))
    lines = []
    for (lang, step), seqs in scopes.items():
        common = {pk for _, pk in seqs["base"]} & {pk for _, pk in seqs["now"]}
        before = [pk for _, pk in sorted(seqs["base"]) if pk in common]
        after = [pk for _, pk in sorted(seqs["now"]) if pk in common]
        if before != after:
            item = cfg["title"]
            if step in steps:
                item = f"Cards of {_name(step_model, steps[step])}"
            lines.append({"part": _part(model), "lang": lang, "item": item, "text": "Order changed"})
    return lines


def editor_link(part, lang):
    query = {"lang": lang or LANGS[0][0]}
    if PARTS[part]["page"]:
        query["page"] = PARTS[part]["page"]
    query["part"] = part
    return f"{reverse('dashboard:editor')}?{urlencode(query)}"


def pending_changes():
    base, _from_file = baseline()
    return diff(base, current_content())


def grouped(lines, limit=LIMIT):
    names = dict(LANGS)
    groups = []
    for line in lines[:limit]:
        part, lang = line["part"], line["lang"]
        if not groups or groups[-1]["part"] != part:
            groups.append({"part": part, "title": PARTS[part]["title"], "languages": []})
        languages = groups[-1]["languages"]
        if not languages or languages[-1]["code"] != lang:
            languages.append({"code": lang, "label": names.get(lang, "All languages"),
                              "url": editor_link(part, lang), "lines": []})
        languages[-1]["lines"].append(line)
    return {"groups": groups, "count": len(lines), "more": max(0, len(lines) - limit)}


def summary(limit=LIMIT):
    base, from_file = baseline()
    lines = diff(base, current_content())
    return {**grouped(lines, limit), "from_file": from_file}
