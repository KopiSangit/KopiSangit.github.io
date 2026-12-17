from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from dashboard.preview import staff_preview

from .content import ACTIVITIES_PAGE, PRODUCTS_PAGE, build_context


def _language(lang):
    codes = [code for code, _ in settings.SITE_LANGUAGES]
    language = lang or codes[0]
    if language not in codes:
        raise Http404("Unknown language")
    return language


@staff_preview
def home(request, lang=None):
    language = _language(lang)
    root = "" if lang is None else "../"
    return render(request, "site/home.html", build_context(language, root))


@staff_preview
def products(request, lang=None):
    language = _language(lang)
    root = "../" if lang is None else "../../"
    return render(request, "site/products.html", build_context(language, root, PRODUCTS_PAGE))


@staff_preview
def activities(request, lang=None):
    language = _language(lang)
    root = "../" if lang is None else "../../"
    return render(request, "site/activities.html", build_context(language, root, ACTIVITIES_PAGE))
