import re
from datetime import date
from urllib.parse import quote

from django.conf import settings

from .models import (
    About,
    AboutFeature,
    Activity,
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


PRODUCTS_PAGE = "products/"
ACTIVITIES_PAGE = "activities/"


def page_path(code):
    default = settings.SITE_LANGUAGES[0][0]
    return "" if code == default else f"{code}/"


SHARE_IMAGE = "share.jpg"
OG_LOCALES = {"en": "en_US", "id": "id_ID", "zh": "zh_CN", "ko": "ko_KR"}


def seo_context(language, page=""):
    site = settings.SITE_URL.rstrip("/")
    if not site:
        return {}
    return {
        "page_url": f"{site}/{page_path(language)}{page}",
        "default_url": f"{site}/{page}",
        "alternates": [(code, f"{site}/{page_path(code)}{page}") for code, _label in settings.SITE_LANGUAGES],
        "image_url": f"{site}/media/{SHARE_IMAGE}",
        "locale": OG_LOCALES.get(language, language),
    }


def contact_methods(c, text=None):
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


def products(language):
    english = {p.bean: p.persona_video for p in Product.objects.filter(language="en").exclude(bean="")}
    items = list(Product.objects.filter(language=language, is_active=True))
    for product in items:
        if not product.persona_video and product.bean:
            product.persona_video = english.get(product.bean)
    return items


EXCERPT_WORDS = 20
EXCERPT_CHARS = 40


def excerpt(text, language):
    if language == "zh":
        return text[:EXCERPT_CHARS].rstrip() + "…" if len(text) > EXCERPT_CHARS else ""
    words = text.split()
    return " ".join(words[:EXCERPT_WORDS]) + "…" if len(words) > EXCERPT_WORDS else ""


def activity_cards(language):
    cards = list(Activity.objects.filter(language=language, is_active=True))
    for card in cards:
        card.excerpt = excerpt(card.description, language)
    return cards


def map_embed_url(location, language):
    url = location.maps_embed_url
    if not url or "hl=" in url or "/maps/embed?pb=" in url:
        return url
    return f"{url}{'&' if '?' in url else '?'}hl={language}"


def journey_stages(language, text):
    steps = list(JourneyStep.objects.filter(language=language).prefetch_related("cards"))
    labels = {key: getattr(text, f"journey_label_{key}") for key, _ in JourneyCard.TYPES} if text else {}
    names = [step.slug or f"stage-{n}" for n, step in enumerate(steps, start=1)]
    stages = []
    for n, step in enumerate(steps, start=1):
        cards = list(step.cards.all())
        for card in cards:
            card.label = labels.get(card.card_type, "")
        count = ""
        if text and cards:
            count = (text.journey_card_one if len(cards) == 1 else text.journey_card_many).replace("{n}", str(len(cards)))
        stages.append({
            "n": n, "name": names[n - 1], "step": step, "cards": cards, "count_label": count,
            "prev": names[n - 2] if n > 1 else None, "next": names[n] if n < len(steps) else None,
        })
    return stages


def stage_link(step):
    site = settings.SITE_URL.rstrip("/")
    return f"{site}/{page_path(step.language)}?ref=qr-{step.slug}#{step.slug}"


def build_context(language, root="", page=""):
    text = SiteText.objects.filter(language=language).first()
    location = ContactDetails.objects.filter(pk=1).first() or ContactDetails()
    contacts = contact_methods(location, text)
    whatsapp = next((m["link"] for m in contacts if m["key"] == "whatsapp"), "#kontak")
    home = root + page_path(language) if page else ""
    nav = []
    if text:
        nav = [
            (text.nav_about, home + "#tentang"),
            (text.nav_journey, home + "#kebun"),
            (text.nav_quiz, home + "#kuis"),
            (text.nav_contact, home + "#kontak"),
        ]
    languages = [
        {"code": code, "label": label, "href": root + page_path(code) + page, "active": code == language}
        for code, label in settings.SITE_LANGUAGES
    ]
    return {
        "lang": language,
        "root": root,
        "page": page,
        "home_href": home or "#",
        "products_href": root + page_path(language) + PRODUCTS_PAGE,
        "activities_href": root + page_path(language) + ACTIVITIES_PAGE,
        "activities": activity_cards(language) if page == ACTIVITIES_PAGE else [],
        "goatcounter": settings.GOATCOUNTER_CODE,
        "text": text,
        "copyright": (text.copyright.replace("{year}", str(date.today().year)) if text else ""),
        "opening_hours": [line.strip() for line in text.opening_hours.splitlines() if line.strip()] if text else [],
        "nav": nav,
        "languages": languages,
        "hero": Hero.objects.filter(language=language).first(),
        "about": About.objects.filter(language=language).first(),
        "about_features": AboutFeature.objects.filter(language=language),
        "products": products(language),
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
        "seo": seo_context(language, page),
        "google_verification": settings.GOOGLE_SITE_VERIFICATION,
    }

