"""
Builds everything the public page needs for one language.

Used by the live view (views.home) and by the static build
(`python manage.py build_static`), so both produce the same page.
"""
import re
from datetime import date
from urllib.parse import quote

from django.conf import settings

from .models import (
    About,
    AboutFeature,
    ContactDetails,
    Hero,
    JourneyCard,
    JourneyQuote,
    JourneyStep,
    Product,
    QuizQuestion,
    QuizResult,
    SiteText,
    Statistic,
)


def page_path(code):
    """Path of a language's page, relative to the site root ('' for the default language)."""
    default = settings.SITE_LANGUAGES[0][0]
    return "" if code == default else f"{code}/"


def contact_methods(c, text=None):
    """Contact cards, in the order shown: WhatsApp, Email, Instagram, Google review.
    `c` is the ContactDetails row; the review card needs the page text (its heading is translated)."""
    whatsapp_number = re.sub(r"\D", "", c.whatsapp_number)
    instagram_handle = c.instagram_handle.lstrip("@")
    methods = [
        {"key": "whatsapp", "title": "WhatsApp", "detail": c.whatsapp_display or c.whatsapp_number,
         "link": f"https://wa.me/{whatsapp_number}", "icon": "contact/whatsapp.png"},
        {"key": "email", "title": "Email", "detail": c.email,
         "link": f"mailto:{c.email}", "icon": "contact/email.png"},
        {"key": "instagram", "title": "Instagram", "detail": f"@{instagram_handle}",
         "link": f"https://instagram.com/{instagram_handle}", "icon": "contact/instagram.png"},
    ]
    if text and c.google_review_url:
        methods.append({"key": "review", "title": text.review_title, "detail": text.review_cta,
                        "link": c.google_review_url, "icon": "contact/google.png"})
    return [m for m in methods if m["detail"].strip("@")]


def quiz_results(language, location):
    number = re.sub(r"\D", "", location.whatsapp_number)
    english = {r.bean: r for r in QuizResult.objects.filter(language="en")}
    results = list(QuizResult.objects.filter(language=language))
    for result in results:
        fallback = english.get(result.bean, result)
        if not result.video:
            result.video = fallback.video
        message = location.quiz_whatsapp_message.replace("{coffee}", fallback.coffee)
        result.whatsapp_link = f"https://wa.me/{number}" + (f"?text={quote(message)}" if message else "")
    return results


def map_embed_url(location, language):
    """The Google Maps embed, with Google's own labels in the page's language."""
    url = location.maps_embed_url
    if not url or "hl=" in url or "/maps/embed?pb=" in url:
        return url
    return f"{url}{'&' if '?' in url else '?'}hl={language}"


def journey_stages(language, text):
    """F3: the journey stages with their cards, numbered 1..N. Stage n opens at
    #stage-n (the address printed on the QR signs); the older #step-0n also works."""
    steps = list(JourneyStep.objects.filter(language=language).prefetch_related("cards"))
    labels = {key: getattr(text, f"journey_label_{key}") for key, _ in JourneyCard.TYPES} if text else {}
    stages = []
    for n, step in enumerate(steps, start=1):
        cards = list(step.cards.all())
        for card in cards:
            card.label = labels.get(card.card_type, "")
        count = ""
        if text and cards:
            count = (text.journey_card_one if len(cards) == 1 else text.journey_card_many).replace("{n}", str(len(cards)))
        stages.append({
            "n": n, "step": step, "cards": cards, "count_label": count,
            "prev": n - 1 if n > 1 else None, "next": n + 1 if n < len(steps) else None,
        })
    return stages


def build_context(language, root=""):
    """`root` is the relative path back to the site root ('' or '../'), so the
    built pages also work from a sub-folder such as username.github.io/repo/."""
    text = SiteText.objects.filter(language=language).first()
    location = ContactDetails.objects.filter(pk=1).first() or ContactDetails()
    contacts = contact_methods(location, text)
    whatsapp = next((m["link"] for m in contacts if m["key"] == "whatsapp"), "#kontak")
    nav = []
    if text:
        nav = [
            (text.nav_about, "#tentang"),
            (text.nav_products, "#produk"),
            (text.nav_journey, "#kebun"),
            (text.nav_quiz, "#kuis"),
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
        "opening_hours": [line.strip() for line in text.opening_hours.splitlines() if line.strip()] if text else [],
        "nav": nav,
        "languages": languages,
        "hero": Hero.objects.filter(language=language).first(),
        "about": About.objects.filter(language=language).first(),
        "about_features": AboutFeature.objects.filter(language=language),
        "products": Product.objects.filter(language=language, is_active=True),
        "stages": journey_stages(language, text),
        "quote": JourneyQuote.objects.filter(language=language).first(),
        "stats": Statistic.objects.filter(language=language),
        "contacts": contacts,
        "quiz_questions": QuizQuestion.objects.filter(language=language),
        "quiz_results": quiz_results(language, location),
        "whatsapp_link": whatsapp,
        "location": location,
        "map_embed_url": map_embed_url(location, language),
        "site_url": settings.SITE_URL.rstrip("/"),
    }
