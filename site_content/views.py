from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from dashboard.preview import to_main_site

from .content import ACTIVITIES_PAGE, PRODUCTS_PAGE, build_context


def _language(lang):
    codes = [code for code, _ in settings.SITE_LANGUAGES]
    language = lang or codes[0]
    if language not in codes:
        raise Http404("Unknown language")
    return language


@to_main_site
def home(request, lang=None):
    language = _language(lang)
    root = "" if lang is None else "../"
    return render(request, "site/home.html", build_context(language, root))


@to_main_site
def products(request, lang=None):
    language = _language(lang)
    root = "../" if lang is None else "../../"
    return render(request, "site/products.html", build_context(language, root, PRODUCTS_PAGE))


@to_main_site
def activities(request, lang=None):
    language = _language(lang)
    root = "../" if lang is None else "../../"
    return render(request, "site/activities.html", build_context(language, root, ACTIVITIES_PAGE))
