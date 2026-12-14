"""
Builds everything the public page needs for one language.

Used by the live view (views.home) and by the static build
(`python manage.py build_static`), so both produce the same page.
"""
from datetime import date

from django.conf import settings

from .models import (
    About,
    AboutFeature,
    ExportFeature,
    Hero,
    JourneyQuote,
    JourneyStep,
    Product,
    SiteText,
    Statistic,
)


def page_path(code):
    """Path of a language's page, relative to the site root ('' for the default language)."""
    default = settings.SITE_LANGUAGES[0][0]
    return "" if code == default else f"{code}/"


def contact_methods():
    c = settings.CONTACT
    methods = [
        {"key": "whatsapp", "title": "WhatsApp", "detail": c["whatsapp_display"],
         "link": f"https://wa.me/{c['whatsapp_number']}", "icon": "contact/whatsapp.png"},
        {"key": "email", "title": "Email", "detail": c["email"],
         "link": f"mailto:{c['email']}", "icon": "contact/email.png"},
        {"key": "instagram", "title": "Instagram", "detail": f"@{c['instagram_handle']}",
         "link": f"https://instagram.com/{c['instagram_handle']}", "icon": "contact/instagram.png"},
    ]
    return [m for m in methods if m["detail"].strip("@")]


def build_context(language, root=""):
    """`root` is the relative path back to the site root ('' or '../'), so the
    built pages also work from a sub-folder such as username.github.io/repo/."""
    text = SiteText.objects.filter(language=language).first()
    contacts = contact_methods()
    whatsapp = next((m["link"] for m in contacts if m["key"] == "whatsapp"), "#kontak")
    nav = []
    if text:
        nav = [
            (text.nav_about, "#tentang"),
            (text.nav_products, "#produk"),
            (text.nav_journey, "#kebun"),
            (text.nav_export, "#ekspor"),
            (text.nav_contact, "#kontak"),
        ]
    languages = [
        {"code": code, "label": label, "href": root + page_path(code), "active": code == language}
        for code, label in settings.SITE_LANGUAGES
    ]
    return {
        "lang": language,
        "root": root,
        "text": text,
        "copyright": (text.copyright.replace("{year}", str(date.today().year)) if text else ""),
        "nav": nav,
        "languages": languages,
        "hero": Hero.objects.filter(language=language).first(),
        "about": About.objects.filter(language=language).first(),
        "about_features": AboutFeature.objects.filter(language=language),
        "products": Product.objects.filter(language=language, is_active=True),
        "steps": JourneyStep.objects.filter(language=language),
        "quote": JourneyQuote.objects.filter(language=language).first(),
        "stats": Statistic.objects.filter(language=language),
        "export_features": ExportFeature.objects.filter(language=language),
        "contacts": contacts,
        "whatsapp_link": whatsapp,
        "location": settings.CONTACT,
        "site_url": settings.SITE_URL.rstrip("/"),
    }
