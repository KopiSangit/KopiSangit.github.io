from site_content.models import (
    LINK_NAME_WARNING,
    About,
    AboutFeature,
    Activity,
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

SINGLE = {
    "hero": {"model": Hero, "title": "Hero banner",
             "help": "The full-screen banner at the top of the page.",
             "fields": ["badge", "title", "subtitle", "description", "image"], "shared": ["image"]},
    "about": {"model": About, "title": "About section",
              "help": "Photo, story and the gold years badge.",
              "fields": ["small_heading", "title", "description", "image", "stat_value", "stat_label"],
              "shared": ["image"]},
    "journey-quote": {"model": JourneyQuote, "title": "Journey quote",
                      "help": "The big photo with a quote under the journey steps.",
                      "fields": ["quote", "author", "image"], "shared": ["image"]},
    "page-text": {"model": SiteText, "title": "Page text",
                  "help": "Menu labels, section headings, tagline, contact section texts and opening hours.",
                  "fields": [f.name for f in SiteText._meta.fields if f.name not in ("id", "language", "updated_at")],
                  "shared": ["contact_image"]},
}

LIST = {
    "about-features": {"model": AboutFeature, "title": "About features", "item": "feature",
                       "help": "The small icon cards in the About section.",
                       "fields": ["icon", "title", "description"], "columns": ["icon", "title", "description"]},
    "products": {"model": Product, "title": "Products", "item": "product",
                 "help": "Coffee products. Untick 'Show on site' to hide one without deleting it.",
                 "fields": ["name", "bean", "badge", "roast_level", "description", "notes", "price", "powder_price", "pack_grams",
                            "image", "persona_video", "is_active"],
                 "columns": ["image", "name", "roast_level", "price", "powder_price", "is_active"],
                 "prices": ["price", "powder_price"],
                 "shared": ["bean", "price", "powder_price", "pack_grams", "image", "is_active"]},
    "journey": {"model": JourneyStep, "title": "Journey steps", "item": "step",
                "help": "'From Farm to Cup' process steps. Numbers (01, 02 ...) follow the order. "
                        "Visitors tap a step to open its cards: press Cards to add them. "
                        "Each step has its own QR link, shown under it. Moving a step up or down doesn't change "
                        "its link; changing its link name does.",
                "fields": ["title", "slug", "description", "image"], "columns": ["step_number", "image", "title", "slug"],
                "warnings": {"slug": LINK_NAME_WARNING}, "links": True,
                "shared": ["image"], "untranslated": ["slug"],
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
    "quiz-questions": {"model": QuizQuestion, "title": "Quiz questions", "item": "question",
                       "help": "The personality quiz asks these one at a time. Each answer counts for one coffee; "
                               "visitors see the answers in a random order.",
                       "fields": ["question", "option_regular", "option_dark", "option_excelsa"],
                       "columns": ["question"]},
    "quiz-results": {"model": QuizResult, "title": "Quiz results", "item": "result",
                     "help": "One result per coffee. The coffee with the most answers wins; "
                             "a tie goes to Regular, then Dark, then Excelsa.",
                     "fields": ["bean", "name", "coffee", "description", "video"],
                     "columns": ["name", "bean", "coffee"]},
    "activities": {"model": Activity, "title": "Activities", "item": "activity",
                   "help": "Cards on the Activities page, opened from the second button on the hero banner. "
                           "Untick 'Show on site' to hide one without deleting it.",
                   "fields": ["title", "price", "description", "image", "is_active"],
                   "columns": ["image", "title", "price", "is_active"],
                   "shared": ["image", "is_active"]},
}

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
    ("Quiz questions", "dashboard:list", {"section": "quiz-questions"}),
    ("Quiz results", "dashboard:list", {"section": "quiz-results"}),
    ("Activities", "dashboard:list", {"section": "activities"}),
    ("Contact details", "dashboard:contact", {}),
    ("Publish", "dashboard:publish", {}),
    ("Logins", "dashboard:logins", {}),
    ("Account", "dashboard:password", {}),
]

ALL_MODELS = [cfg["model"] for cfg in SINGLE.values()] + [cfg["model"] for cfg in LIST.values()]

