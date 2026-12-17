import json
import re
import urllib.error
import urllib.request
from xml.sax.saxutils import escape, unescape

from django.conf import settings
from django.db import models

from .models import HandTranslation

SOURCE = settings.SITE_LANGUAGES[0][0]
PLACEHOLDER = re.compile(r"\{[a-z_]+\}")
KEEP = re.compile(r"</?keep>")
TARGETS = {"zh": "ZH-HANS"}


class TranslationError(Exception):
    pass


def configured():
    return bool(settings.DEEPL_API_KEY)


def text_fields(cfg):
    fields = []
    for name in cfg["fields"]:
        field = cfg["model"]._meta.get_field(name)
        if name in cfg.get("shared", ()) or name in cfg.get("untranslated", ()) or field.choices:
            continue
        if type(field) in (models.CharField, models.TextField):
            fields.append(name)
    return fields


def _label(obj):
    return obj._meta.label_lower


def mark_hand_edited(obj, fields):
    for name in fields:
        HandTranslation.objects.update_or_create(model=_label(obj), object_id=obj.pk, field=name)


def hand_edited(obj):
    return set(HandTranslation.objects.filter(model=_label(obj), object_id=obj.pk).values_list("field", flat=True))


def clear_hand_edited(obj, fields=None):
    marks = HandTranslation.objects.filter(model=_label(obj), object_id=obj.pk)
    if fields is not None:
        marks = marks.filter(field__in=fields)
    marks.delete()


def _endpoint(key):
    host = "api-free.deepl.com" if key.endswith(":fx") else "api.deepl.com"
    return f"https://{host}/v2/translate"


def _protect(text):
    return PLACEHOLDER.sub(lambda m: f"<keep>{m.group(0)}</keep>", escape(text))


def _restore(text):
    return unescape(KEEP.sub("", text))


def translate(texts, language):
    texts = list(texts)
    todo = [i for i, t in enumerate(texts) if t and t.strip()]
    if not todo:
        return texts
    key = settings.DEEPL_API_KEY
    if not key:
        raise TranslationError("Automatic translation is not set up: DEEPL_API_KEY is missing.")
    body = json.dumps({
        "text": [_protect(texts[i]) for i in todo],
        "source_lang": "EN",
        "target_lang": TARGETS.get(language, language.upper()),
        "tag_handling": "xml",
        "ignore_tags": ["keep"],
        "preserve_formatting": True,
    }).encode()
    req = urllib.request.Request(_endpoint(key), data=body, method="POST", headers={
        "Authorization": f"DeepL-Auth-Key {key}",
        "Content-Type": "application/json",
        "User-Agent": "kopi-sangit-dashboard",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        reasons = {403: "DeepL refused the key. Check DEEPL_API_KEY.",
                   456: "This month's free DeepL allowance is used up."}
        raise TranslationError(reasons.get(e.code, f"DeepL answered with error {e.code}.")) from e
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise TranslationError("Could not reach DeepL. Try again in a moment.") from e
    result = list(texts)
    for i, item in zip(todo, data["translations"]):
        result[i] = _restore(item["text"])
    return result
