from django.contrib import messages
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.http import require_GET, require_http_methods

from site_content.content import stage_link
from site_content.models import SiteText

from . import publish as publisher
from .sections import LIST, PAGES, PARTS, SECTION_PARTS, SINGLE
from .views import (
    LANGS, _after_form_save, _auto_publish, _cfg, _contact_form, _delete_item, _form_class, _item_form, _lang,
    _link_change_warning, _link_name_mismatches, _move_item, _save_contact, _save_single, _set_accept, _single_form,
    _translate_context, _translate_from_source, staff_member_required,
)


def _page(request):
    page = request.GET.get("page") or request.POST.get("page") or ""
    return page if page in PAGES else ""


def _part(part):
    if part not in PARTS:
        raise Http404("Unknown part")
    return PARTS[part]


def _on_page(cfg, page):
    return cfg["page"] is None or cfg["page"] == page


def editor_url(lang, page="", part=None):
    query = {"lang": lang}
    if page:
        query["page"] = page
    if part:
        query["part"] = part
    return f"{reverse('dashboard:editor')}?{urlencode(query)}"


def preview_url(lang, page=""):
    path = reverse("dashboard:preview")
    if lang != LANGS[0][0]:
        path += f"{lang}/"
    if page:
        path += f"{page}/"
    return f"{path}?edit=1"


def _part_url(part, lang, page):
    return f"{reverse('dashboard:editor_part', args=[part])}?{urlencode({'lang': lang, 'page': page})}"


def _fields(form):
    for field in form:
        _set_accept(form, field)
    return list(form)


def _form_node(key, kind, title, form, bound, help_text="", cfg=None, obj=None):
    node = {"key": key, "kind": kind, "title": title, "help": help_text, "form": form, "note": "", "warning": "",
            "messages": [], "via": "", "translate": _translate_context(cfg, obj) if cfg else {}}
    if bound and bound["key"] == key:
        node.update(form=bound.get("form") or form, note=bound.get("note", ""), warning=bound.get("warning", ""),
                    messages=bound.get("messages", []), via=bound.get("via", ""))
    node["form"].auto_id = "ed-" + key.replace(":", "-") + "-%s"
    node["fields"] = _fields(node["form"])
    return node


def _page_text(lang):
    return SiteText.objects.filter(language=lang).first() or SiteText(language=lang)


def _text_cfg(names):
    return {**SINGLE["page-text"], "fields": names}


def _text_node(names, lang, bound):
    instance = _page_text(lang)
    form = _form_class(SiteText, {"fields": names})(instance=instance)
    return _form_node("text", "form", "Text", form, bound, cfg=_text_cfg(names), obj=instance)


def _all_used(cfg, objs):
    name = cfg.get("one_each")
    if not name:
        return False
    choices = {value for value, _ in cfg["model"]._meta.get_field(name).choices}
    return choices <= {getattr(obj, name) for obj in objs}


def _list_node(section, lang, parent, bound, help_text=None):
    cfg = LIST[section]
    suffix = f":{parent.pk}" if parent is not None else ""
    key = f"list:{section}{suffix}"
    scope = {"language": lang}
    if parent is not None:
        scope[cfg["parent"]["field"]] = parent
    objs = list(cfg["model"].objects.filter(**scope).order_by("order", "id"))
    opened = bound.get("open") if bound else None
    items = []
    for n, obj in enumerate(objs):
        item = _form_node(f"item:{section}:{obj.pk}", "item", str(obj), _item_form(cfg, obj, parent, lang), bound,
                          cfg=cfg, obj=obj)
        image = getattr(obj, "image", None)
        item.update(obj=obj, list_key=key, first=n == 0, last=n == len(objs) - 1, thumb=image if image else None,
                    hidden=getattr(obj, "is_active", True) is False,
                    link=stage_link(obj) if cfg.get("links") else "",
                    children=_list_node(cfg["child"]["section"], lang, obj, bound) if cfg.get("child") else None)
        item["open"] = bool(item["note"] or item["warning"] or item["messages"] or item["form"].errors
                            or opened == item["key"]
                            or (item["children"] and item["children"]["active"]))
        items.append(item)
    new = _form_node(f"new:{section}{suffix}", "new", f"Add {cfg['item']}", _item_form(cfg, None, parent, lang), bound)
    new.update(open=bool(new["form"].errors), list_key=key)
    full = _all_used(cfg, objs)
    if full and not new["form"].errors:
        new = None
    node = {
        "key": key, "kind": "list", "section": section, "cfg": cfg, "parent": parent, "items": items, "new": new,
        "title": cfg["title"] if parent is None else f"Cards of stage {parent.step_number}",
        "help": cfg.get("help", "") if help_text is None else help_text,
        "notes": _link_name_mismatches(cfg["model"], lang) if cfg.get("links") else [],
        "note": bound.get("note", "") if bound and bound["key"] == key else "",
        "messages": bound.get("messages", []) if bound and bound["key"] == key else [],
        "full_note": cfg.get("full_note", "") if new is None else "",
    }
    node["active"] = bool(node["note"] or (new and new["open"]) or any(i["open"] for i in items))
    return node


def _nodes(part, lang, bound=None):
    nodes = []
    for block in PARTS[part]["blocks"]:
        kind, arg = block[0], block[1]
        if kind == "text":
            nodes.append(_text_node(arg, lang, bound))
        elif kind == "single":
            cfg = SINGLE[arg]
            help_text = "" if cfg["help"] == PARTS[part]["help"] else cfg["help"]
            form = _single_form(cfg, lang)
            nodes.append(_form_node(f"single:{arg}", "form", cfg["title"], form, bound, help_text, cfg, form.instance))
        elif kind == "contact":
            nodes.append(_form_node("contact", "form", "Contact details", _contact_form(), bound,
                                    "Shared by all languages: a change here shows on every language."))
        elif kind == "list":
            nodes.append(_list_node(arg, lang, None, bound, block[2] if len(block) > 2 else None))
    return nodes


def _find(nodes, key):
    for node in nodes:
        if node is None:
            continue
        if node["key"] == key:
            return node
        if node["kind"] == "list":
            found = _find([node["new"]] + node["items"], key)
            if found:
                return found
        if node["kind"] == "item" and node.get("children"):
            found = _find([node["children"]], key)
            if found:
                return found
    return None


def _panel_context(part, lang, page, bound=None):
    cfg = PARTS[part]
    return {"part": part, "part_cfg": cfg, "nodes": _nodes(part, lang, bound), "lang": lang,
            "lang_label": dict(LANGS)[lang], "page": page, "action": _part_url(part, lang, page)}


def _sections(part):
    sections = set()
    for block in PARTS[part]["blocks"]:
        if block[0] in ("single", "list"):
            sections.add(block[1])
            child = LIST[block[1]].get("child") if block[0] == "list" else None
            if child:
                sections.add(child["section"])
    return sections


def _is_ajax(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


@staff_member_required
def editor(request):
    lang = _lang(request)
    page = _page(request)
    part = request.GET.get("part")
    part = part if part in PARTS else None
    if part and not _on_page(PARTS[part], page):
        page = PARTS[part]["page"]
    return render(request, "dashboard/editor.html", _editor_context(lang, page, part))


def _editor_context(lang, page, part, panel=None):
    return {
        "lang": lang, "page": page, "part": part,
        "panel": panel or (_panel_context(part, lang, page) if part else None),
        "preview_src": preview_url(lang, page),
        "languages": [{"code": code, "label": label, "url": editor_url(code, page, part), "active": code == lang}
                      for code, label in LANGS],
        "pages": [{"label": label, "url": editor_url(lang, key, part if part and _on_page(PARTS[part], key) else None),
                   "active": key == page} for key, label in PAGES.items()],
        "parts": [{"key": key, "title": cfg["title"], "url": editor_url(lang, page, key),
                   "fetch": _part_url(key, lang, page)}
                  for key, cfg in PARTS.items() if _on_page(cfg, page)],
        "unpublished": publisher.has_unpublished_changes(),
        "preview_map": {preview_url(code, key).split("?")[0]: editor_url(code, key)
                        for code, _label in LANGS for key in PAGES},
    }


def _respond(request, part, lang, page, bound, key, saved):
    if not _is_ajax(request) and saved:
        return redirect(editor_url(lang, page, part))
    bound = {**bound, "messages": [(m.tags, str(m)) for m in messages.get_messages(request)]}
    if not _is_ajax(request):
        panel = _panel_context(part, lang, page, bound)
        return render(request, "dashboard/editor.html", _editor_context(lang, page, part, panel))
    panel = _panel_context(part, lang, page, bound)
    node = _find(panel["nodes"], key)
    template = "dashboard/_editor_list.html" if node["kind"] == "list" else "dashboard/_editor_node.html"
    html = render_to_string(template, {**panel, "node": node}, request=request)
    response = HttpResponse(html)
    response["X-Editor-Block"] = key
    response["X-Editor-Saved"] = {True: "1", False: "0"}.get(saved, "")
    return response


def _translated(request, part, lang, page, key, cfg, obj):
    if _translate_from_source(request, cfg, obj):
        return _respond(request, part, lang, page, {"key": key, "note": _saved_note(request), "via": "translate"}, key, True)
    return _respond(request, part, lang, page, {"key": key, "via": "translate"}, key, None)


def _saved_note(request):
    published = _auto_publish(request)
    return published[1] if published else "Saved"


@staff_member_required
@require_http_methods(["GET", "POST"])
def editor_part(request, part):
    _part(part)
    lang = _lang(request)
    page = _page(request)
    if request.method == "GET":
        if not _is_ajax(request):
            return redirect(editor_url(lang, page, part))
        return render(request, "dashboard/_editor_panel.html", _panel_context(part, lang, page))

    key = request.POST.get("block", "")
    action = request.POST.get("action", "save")
    bits = key.split(":")
    kind = bits[0]
    data, files = request.POST, request.FILES

    if kind == "text":
        names = next((b[1] for b in PARTS[part]["blocks"] if b[0] == "text"), None)
        if not names:
            raise Http404("No text here")
        if action == "translate":
            obj = get_object_or_404(SiteText, language=lang)
            return _translated(request, part, lang, page, key, _text_cfg(names), obj)
        form = _form_class(SiteText, {"fields": names})(data, files, instance=_page_text(lang))
        if form.is_valid():
            _after_form_save(request, SINGLE["page-text"], form, form.save())
            return _respond(request, part, lang, page, {"key": key, "note": _saved_note(request)}, key, True)
        return _respond(request, part, lang, page, {"key": key, "form": form}, key, False)

    if kind == "contact":
        if not any(b[0] == "contact" for b in PARTS[part]["blocks"]):
            raise Http404("No contact details here")
        form = _contact_form(data)
        if form.is_valid():
            _save_contact(form)
            return _respond(request, part, lang, page, {"key": key, "note": _saved_note(request)}, key, True)
        return _respond(request, part, lang, page, {"key": key, "form": form}, key, False)

    section = bits[1] if len(bits) > 1 else ""
    if section not in _sections(part):
        raise Http404("Unknown section")

    if kind == "single" and section in SINGLE and action == "translate":
        obj = get_object_or_404(SINGLE[section]["model"], language=lang)
        return _translated(request, part, lang, page, key, SINGLE[section], obj)

    if kind == "single" and section in SINGLE:
        form = _single_form(SINGLE[section], lang, data, files)
        if form.is_valid():
            _after_form_save(request, SINGLE[section], form, _save_single(form, lang))
            return _respond(request, part, lang, page, {"key": key, "note": _saved_note(request)}, key, True)
        return _respond(request, part, lang, page, {"key": key, "form": form}, key, False)

    cfg = LIST.get(section)
    if cfg is None or len(bits) not in (2, 3) or (len(bits) == 3 and not bits[2].isdigit()):
        raise Http404("Unknown block")
    p = cfg.get("parent")

    if kind == "new":
        parent = None
        if p:
            if len(bits) != 3:
                raise Http404("Missing parent")
            parent = get_object_or_404(p["model"], pk=bits[2], language=lang)
        list_key = f"list:{section}" + (f":{parent.pk}" if parent is not None else "")
        form = _item_form(cfg, None, parent, lang, data, files)
        if form.is_valid():
            item = form.save()
            _after_form_save(request, cfg, form, item)
            note = _saved_note(request)
            bound = {"key": f"item:{section}:{item.pk}", "note": "Added" if note == "Saved" else note}
            return _respond(request, part, lang, page, bound, list_key, True)
        return _respond(request, part, lang, page, {"key": key, "form": form}, key, False)

    if kind != "item" or len(bits) != 3:
        raise Http404("Unknown block")
    obj = get_object_or_404(cfg["model"], pk=bits[2], language=lang)
    parent = getattr(obj, p["field"]) if p else None
    list_key = f"list:{section}" + (f":{parent.pk}" if parent is not None else "")

    if action == "delete":
        _delete_item(cfg, obj)
        note = _saved_note(request)
        bound = {"key": list_key, "note": f"Deleted the {cfg['item']}" if note == "Saved" else note}
        return _respond(request, part, lang, page, bound, list_key, True)
    if action in ("up", "down"):
        _move_item(cfg, obj, action)
        return _respond(request, part, lang, page, {"key": key, "open": key}, list_key, True)
    if action == "translate":
        return _translated(request, part, lang, page, key, cfg, obj)
    if action != "save":
        raise Http404("Unknown action")

    old_link = stage_link(obj) if cfg.get("links") else ""
    form = _item_form(cfg, obj, parent, lang, data, files)
    if form.is_valid():
        item = form.save()
        _after_form_save(request, cfg, form, item)
        bound = {"key": key, "note": _saved_note(request), "warning": _link_change_warning(cfg, old_link, item)}
        return _respond(request, part, lang, page, bound, key, True)
    return _respond(request, part, lang, page, {"key": key, "form": form}, key, False)



def _to_part(part, lang):
    return redirect(editor_url(lang, PARTS[part]["page"] or "", part))


@staff_member_required
@require_GET
def old_single(request, section):
    _cfg(SINGLE, section)
    return _to_part(SECTION_PARTS[section], _lang(request))


@staff_member_required
@require_GET
def old_list(request, section, pk=None):
    cfg = _cfg(LIST, section)
    parent = request.GET.get("parent") or ""
    if pk:
        lang = get_object_or_404(cfg["model"], pk=pk).language
    elif cfg.get("parent") and parent.isdigit():
        lang = get_object_or_404(cfg["parent"]["model"], pk=parent).language
    else:
        lang = _lang(request)
    return _to_part(SECTION_PARTS[section], lang)


@staff_member_required
@require_GET
def old_contact(request):
    return _to_part("contact", LANGS[0][0])
