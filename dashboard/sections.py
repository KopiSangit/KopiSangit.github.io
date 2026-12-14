"""
Which content the dashboard can edit, in one place.

SINGLE sections have exactly one record per language (edited on one form).
LIST sections have many ordered records per language (list + add/edit/delete/reorder).
A LIST section with a "parent" lists the records of one parent record instead
(stage cards belong to one journey stage); the parent's section links to it via "child".
To add a new editable section later (e.g. an FAQ), add a model in
site_content/models.py, then add one entry here and one link in NAV.
"""
from site_content.models import (
    About,
    AboutFeature,
    ExportFeature,
    Hero,
    JourneyCard,
    JourneyQuote,
    JourneyStep,
    Product,
    SiteText,
    Statistic,
)

SINGLE = {
    "hero": {"model": Hero, "title": "Hero banner",
             "help": "The full-screen banner at the top of the page.",
             "fields": ["badge", "title", "subtitle", "description", "image", "cta_products", "cta_whatsapp"]},
    "about": {"model": About, "title": "About section",
              "help": "Photo, story and the gold years badge.",
              "fields": ["eyebrow", "title", "description", "image", "stat_value", "stat_label"]},
    "journey-quote": {"model": JourneyQuote, "title": "Journey quote",
                      "help": "The big photo with a quote under the journey steps.",
                      "fields": ["quote", "author", "image"]},
    "page-text": {"model": SiteText, "title": "Page text",
                  "help": "Menu labels, section headings, tagline, contact section texts and opening hours.",
                  "fields": [f.name for f in SiteText._meta.fields if f.name not in ("id", "language", "updated_at")]},
}

LIST = {
    "about-features": {"model": AboutFeature, "title": "About features", "item": "feature",
                       "help": "The small icon cards in the About section.",
                       "fields": ["icon", "title", "description"], "columns": ["icon", "title", "description"]},
    "products": {"model": Product, "title": "Products", "item": "product",
                 "help": "Coffee products. Untick 'Show on site' to hide one without deleting it.",
                 "fields": ["name", "badge", "roast_level", "description", "notes", "image", "is_active"],
                 "columns": ["image", "name", "roast_level", "is_active"]},
    "journey": {"model": JourneyStep, "title": "Journey steps", "item": "step",
                "help": "'From Farm to Cup' process steps. Numbers (01, 02 ...) follow the order. "
                        "Visitors tap a step to open its cards: press Cards to add them. "
                        "Each step has its own link (#stage-1, #stage-2 ...) that its QR sign can point to.",
                "fields": ["title", "description", "image"], "columns": ["step_number", "image", "title"],
                "child": {"section": "journey-cards", "label": "Cards", "related": "cards"}},
    "journey-cards": {"model": JourneyCard, "title": "Stage cards", "item": "card",
                      "parent": {"field": "step", "model": JourneyStep, "section": "journey"},
                      "help": "Cards that open when a visitor taps this stage or scans its QR sign. "
                              "The stage's own photo and description always come first, as 'About this stage'. "
                              "Cards are per language: add them on the stage in each language.",
                      "fields": ["card_type", "title", "text", "image"], "columns": ["card_type", "image", "title"]},
    "statistics": {"model": Statistic, "title": "Statistics", "item": "statistic",
                   "help": "The row of big numbers.",
                   "fields": ["value", "label"], "columns": ["value", "label"]},
    "export": {"model": ExportFeature, "title": "Export features", "item": "feature",
               "help": "Cards in the Export & Import section.",
               "fields": ["icon", "title", "description"], "columns": ["icon", "title", "description"]},
}

# Sidebar: (label, url name, kwargs)
NAV = [
    ("Overview", "dashboard:home", {}),
    ("Page text", "dashboard:single", {"section": "page-text"}),
    ("Hero banner", "dashboard:single", {"section": "hero"}),
    ("About", "dashboard:single", {"section": "about"}),
    ("About features", "dashboard:list", {"section": "about-features"}),
    ("Products", "dashboard:list", {"section": "products"}),
    ("Journey steps", "dashboard:list", {"section": "journey"}),
    ("Journey quote", "dashboard:single", {"section": "journey-quote"}),
    ("Statistics", "dashboard:list", {"section": "statistics"}),
    ("Export", "dashboard:list", {"section": "export"}),
    ("Contact details", "dashboard:contact", {}),
    ("Publish", "dashboard:publish", {}),
    ("Account", "dashboard:password", {}),
]

ALL_MODELS = [cfg["model"] for cfg in SINGLE.values()] + [cfg["model"] for cfg in LIST.values()]
