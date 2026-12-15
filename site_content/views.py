from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from .content import PRODUCTS_PAGE, build_context


def home(request, lang=None):
    """The one-page site. '/' is the default language, '/id/' etc. the others."""
    codes = [code for code, _ in settings.SITE_LANGUAGES]
    language = lang or codes[0]
    if language not in codes:
        raise Http404("Unknown language")
    root = "" if lang is None else "../"
    return render(request, "site/home.html", build_context(language, root))


def products(request, lang=None):
    codes = [code for code, _ in settings.SITE_LANGUAGES]
    language = lang or codes[0]
    if language not in codes:
        raise Http404("Unknown language")
    root = "../" if lang is None else "../../"
    return render(request, "site/products.html", build_context(language, root, PRODUCTS_PAGE))
