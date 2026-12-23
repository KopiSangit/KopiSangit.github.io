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
                     "columns": ["name", "bean", "coffee"],
                     "one_each": "bean",
                     "full_note": "Every coffee has its result in this language. Open one above to change it."},
    "activities": {"model": Activity, "title": "Activities", "item": "activity",
                   "help": "Cards on the Activities page, opened from the second button on the hero banner. "
                           "Untick 'Show on site' to hide one without deleting it.",
                   "fields": ["title", "price", "description", "image", "is_active"],
                   "columns": ["image", "title", "price", "is_active"],
                   "shared": ["image", "is_active"]},
}

PARTS = {
    "header": {"title": "Header & menu", "page": None, "selector": "#navbar",
               "help": "The menu bar at the top of every page, and how the site shows up in a browser tab and on Google.",
               "blocks": [("text", ["seo_title", "footer_description", "nav_about", "nav_products", "nav_journey",
                                    "nav_quiz", "nav_contact"])]},
    "hero": {"title": "Hero banner", "page": "", "selector": ".hero",
             "help": "The full-screen banner at the top of the page.",
             "blocks": [("single", "hero"), ("text", ["scroll_label"])]},
    "about": {"title": "About", "page": "", "selector": "#tentang",
              "help": "Photo, story, the gold years badge and the small icon cards.",
              "blocks": [("single", "about"), ("list", "about-features")]},
    "tagline": {"title": "Tagline", "page": "", "selector": ".tagline",
                "help": "The gold strip with a short quote. Leave it empty to hide the strip.",
                "blocks": [("text", ["tagline"])]},
    "journey": {"title": "Farm to cup", "page": "", "selector": "#kebun",
                "help": "Visitors tap a stage to open its cards. Numbers (01, 02 ...) follow the order. "
                        "Each stage has its own QR link: moving a stage up or down keeps it, changing its link name "
                        "changes it.",
                "blocks": [("text", ["journey_eyebrow", "journey_title", "journey_card_one", "journey_card_many",
                                     "journey_stage", "journey_close", "journey_label_about", "journey_label_how",
                                     "journey_label_fact", "journey_label_try", "journey_label_other",
                                     "journey_prev", "journey_next"]),
                           ("list", "journey", ""), ("single", "journey-quote")]},
    "stats": {"title": "Statistics", "page": "", "selector": ".stats",
              "help": "The row of big numbers.",
              "blocks": [("list", "statistics")]},
    "quiz": {"title": "Personality quiz", "page": "", "selector": "#kuis",
             "help": "The quiz asks the questions one at a time, then shows one of the results.",
             "blocks": [("text", ["quiz_title", "quiz_intro", "quiz_start", "quiz_progress", "quiz_result_eyebrow",
                                  "quiz_order_button", "quiz_retake", "quiz_back"]),
                        ("list", "quiz-questions"), ("list", "quiz-results")]},
    "products": {"title": "Products", "page": "products", "selector": "#produk",
                 "help": "The products page, opened from the first button on the hero banner.",
                 "blocks": [("text", ["products_eyebrow", "products_title", "products_description",
                                      "export_description", "products_beans_label", "products_powder_label",
                                      "products_pack_label", "products_cta"]),
                            ("list", "products")]},
    "activities": {"title": "Activities", "page": "activities", "selector": ".activities-page",
                   "help": "The activities page, opened from the second button on the hero banner.",
                   "blocks": [("text", ["activities_title", "activities_intro", "activities_read_more",
                                        "activities_close", "activities_note"]),
                              ("list", "activities")]},
    "contact": {"title": "Contact & footer", "page": None, "selector": "#kontak",
                "help": "The contact cards, map and opening hours at the bottom of every page.",
                "blocks": [("text", ["contact_image", "contact_eyebrow", "contact_title", "contact_description",
                                     "review_title", "review_cta", "map_title", "map_link_label", "hours_title",
                                     "opening_hours", "copyright"]),
                           ("contact", None)]},
}

SECTION_PARTS = {"page-text": "header", "contact": "contact"}
for _part, _cfg in PARTS.items():
    for _block in _cfg["blocks"]:
        if _block[0] in ("single", "list"):
            SECTION_PARTS.setdefault(_block[1], _part)
            if _block[0] == "list" and LIST[_block[1]].get("child"):
                SECTION_PARTS.setdefault(LIST[_block[1]]["child"]["section"], _part)

TEXT_PARTS = {name: key for key, cfg in PARTS.items() for block in cfg["blocks"] if block[0] == "text"
              for name in block[1]}

PAGES = {"": "Home", "products": "Products page", "activities": "Activities page"}

NAV = [
    ("Edit website", "dashboard:editor", {}),
    ("Overview", "dashboard:home", {}),
    ("Publish", "dashboard:publish", {}),
    ("Logins", "dashboard:logins", {}),
    ("Account", "dashboard:password", {}),
]

ALL_MODELS = [cfg["model"] for cfg in SINGLE.values()] + [cfg["model"] for cfg in LIST.values()]

