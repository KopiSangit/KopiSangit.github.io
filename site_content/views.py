from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from .content import build_context


def _language(lang):
    codes = [code for code, _ in settings.SITE_LANGUAGES]
    language = lang or codes[0]
    if language not in codes:
        raise Http404("Unknown language")
    return language


def home(request, lang=None):
    """The one-page site. '/' is the default language, '/id/' etc. the others."""
    language = _language(lang)
    root = "" if lang is None else "../"
    return render(request, "site/home.html", build_context(language, root))
