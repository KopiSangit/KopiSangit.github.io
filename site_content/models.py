"""
Content shown on the public one-page site.

Like the Laravel version, every piece of text is stored once per language
(`language` = "en" / "id"). Contact details (WhatsApp, email, Instagram,
location) are shared across languages and stored in ContactDetails.
"""
from pathlib import PurePosixPath

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.validators import FileExtensionValidator
from django.db import models

from .images import to_webp, webp_name

LANGUAGE_CHOICES = [(code, label) for code, label in settings.SITE_LANGUAGES]


class OptimizedImagesModel(models.Model):
    """Shrinks new photo uploads to WebP when the record is saved (F8)."""

    # Widest a photo of this model is ever shown (2x for sharp phone screens).
    image_max_width = 1600

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        for field in self._meta.fields:
            if isinstance(field, models.ImageField):
                file = getattr(self, field.name)
                if file and not file._committed:  # a new upload, not yet stored
                    data = to_webp(file, self.image_max_width)
                    file.save(webp_name(PurePosixPath(file.name).name), ContentFile(data), save=False)
        super().save(*args, **kwargs)


class LanguageModel(OptimizedImagesModel):
    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default="en")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class OrderedLanguageModel(LanguageModel):
    order = models.PositiveIntegerField(default=0)

    class Meta:
        abstract = True
        ordering = ["language", "order", "id"]


# --------------------------------------------------------------- one row per language
class SiteText(LanguageModel):
    """Headings and small texts around the page (the Laravel version hard-coded these)."""

    seo_title = models.CharField("Browser tab title", max_length=120, default="")

    nav_about = models.CharField("Menu: about", max_length=60)
    nav_products = models.CharField("Menu: products", max_length=60)
    nav_journey = models.CharField("Menu: plantation / journey", max_length=60)
    nav_export = models.CharField("Menu: export", max_length=60)
    nav_contact = models.CharField("Menu: contact", max_length=60)
    nav_quiz = models.CharField("Menu: personality quiz", max_length=60, default="Personality Quiz")
    quiz_title = models.CharField("Quiz page: title", max_length=120, default="Find Your Coffee Personality")
    quiz_intro = models.TextField(
        "Quiz page: intro", default="Answer a few quick questions and find out which of our coffees matches your personality.")
    quiz_start = models.CharField("Quiz page: start button", max_length=60, default="Start the quiz")
    quiz_progress = models.CharField(
        "Quiz page: progress", max_length=60, default="Question {n} of {total}",
        help_text="{n} becomes the question number and {total} the number of questions.")
    quiz_result_eyebrow = models.CharField(
        "Quiz page: result heading", max_length=80, default="Your coffee personality is")
    quiz_order_button = models.CharField("Quiz page: WhatsApp button", max_length=60, default="Order on WhatsApp")
    quiz_retake = models.CharField("Quiz page: retake button", max_length=60, default="Retake the quiz")
    scroll_label = models.CharField("Scroll hint under the banner", max_length=30)

    tagline = models.CharField("Gold quote strip", max_length=255)

    products_eyebrow = models.CharField("Products: small heading", max_length=80)
    products_title = models.CharField("Products: title", max_length=120)
    products_description = models.TextField("Products: intro")
    products_cta = models.CharField("Products: order button", max_length=60)
    # F2: words around each product's prices
    products_beans_label = models.CharField("Products: 'Beans' label", max_length=40, blank=True, default="")
    products_powder_label = models.CharField("Products: 'Powder' label", max_length=40, blank=True, default="")
    products_pack_label = models.CharField("Products: pack size wording", max_length=60, blank=True, default="",
                                           help_text="Shown after each price. {grams} becomes the pack size.")

    journey_eyebrow = models.CharField("Journey: small heading", max_length=80)
    journey_title = models.CharField("Journey: title", max_length=120)
    # F3: words around the stage cards
    journey_stage = models.CharField("Journey: the word 'Stage'", max_length=30, default="Stage")
    journey_card_one = models.CharField("Journey: '1 card' (use {n})", max_length=30, default="{n} card")
    journey_card_many = models.CharField("Journey: '3 cards' (use {n})", max_length=30, default="{n} cards")
    journey_close = models.CharField("Journey: close button", max_length=30, default="Close")
    journey_prev = models.CharField("Journey: previous stage button", max_length=40, default="Previous stage")
    journey_next = models.CharField("Journey: next stage button", max_length=40, default="Next stage")
    journey_label_about = models.CharField("Card label: about this stage", max_length=40, default="About this stage")
    journey_label_how = models.CharField("Card label: how it's grown / made", max_length=40, default="How it's grown")
    journey_label_fact = models.CharField("Card label: fun fact", max_length=40, default="Fun fact")
    journey_label_try = models.CharField("Card label: try it here", max_length=40, default="Try it here")
    journey_label_other = models.CharField("Card label: other", max_length=40, default="Good to know")

    export_eyebrow = models.CharField("Export: small heading", max_length=80)
    export_title = models.CharField("Export: title", max_length=120)
    export_description = models.TextField("Export: intro")

    contact_eyebrow = models.CharField("Contact: small heading", max_length=80)
    contact_title = models.CharField("Contact: title", max_length=120)
    contact_description = models.TextField("Contact: intro")
    contact_image = models.ImageField(
        "Contact: background photo", upload_to="contact/", blank=True,
        help_text="Full-width photo behind the contact section. Empty = the cherries photo.")
    review_title = models.CharField("Contact: review card heading", max_length=60, default="Google Review")
    review_cta = models.CharField("Contact: review card text", max_length=80, default="Rate your visit")
    map_title = models.CharField("Contact: map heading", max_length=80)
    map_link_label = models.CharField("Contact: map link", max_length=60, default="")
    hours_title = models.CharField("Contact: opening hours heading", max_length=60, default="Opening Hours")
    opening_hours = models.TextField(
        "Contact: opening hours", blank=True,
        help_text="One line per row, e.g. 'Daily 08:00 – 17:00'. Leave empty to hide the box.")

    footer_description = models.TextField(
        "Search description", help_text="Short description of the farm shown by Google under the page title.")
    copyright = models.CharField("Bottom line: copyright (use {year})", max_length=120)

    image_max_width = 1920  # contact background, full screen width

    class Meta:
        verbose_name = "page text"
        constraints = [models.UniqueConstraint(fields=["language"], name="sitetext_one_per_language")]

    def __str__(self):
        return f"Page text ({self.language})"


class Hero(LanguageModel):
    image_max_width = 1920  # full-screen banner
    badge = models.CharField(max_length=120)
    title = models.CharField(max_length=120)
    subtitle = models.CharField(max_length=120)
    description = models.TextField()
    image = models.ImageField(upload_to="hero/", blank=True)
    cta_products = models.CharField("Button 1 (scroll to products)", max_length=60)
    cta_whatsapp = models.CharField("Button 2 (WhatsApp)", max_length=60)

    class Meta:
        verbose_name = "hero banner"
        constraints = [models.UniqueConstraint(fields=["language"], name="hero_one_per_language")]

    def __str__(self):
        return f"Hero ({self.language})"


class About(LanguageModel):
    image_max_width = 1200  # half of the 1200 px container
    small_heading = models.CharField("Small heading", max_length=80)
    title = models.CharField(max_length=160)
    description = models.TextField()
    image = models.ImageField(upload_to="about/", blank=True)
    stat_value = models.CharField("Badge number", max_length=20)
    stat_label = models.CharField("Badge label", max_length=60)

    class Meta:
        verbose_name = "about section"
        constraints = [models.UniqueConstraint(fields=["language"], name="about_one_per_language")]

    def __str__(self):
        return f"About ({self.language})"


class JourneyQuote(LanguageModel):
    image_max_width = 1600  # full container width
    quote = models.TextField()
    author = models.CharField(max_length=120)
    image = models.ImageField(upload_to="journey/", blank=True)

    class Meta:
        verbose_name = "journey quote"
        constraints = [models.UniqueConstraint(fields=["language"], name="quote_one_per_language")]

    def __str__(self):
        return f"Journey quote ({self.language})"


# --------------------------------------------------------------- lists per language
class AboutFeature(OrderedLanguageModel):
    icon = models.CharField("Icon (emoji)", max_length=8)
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=160)

    def __str__(self):
        return self.title


class Product(OrderedLanguageModel):
    image_max_width = 800  # product card
    name = models.CharField(max_length=120)
    badge = models.CharField(max_length=40, blank=True)
    roast_level = models.CharField(max_length=60)
    description = models.TextField()
    notes = models.CharField("Tasting notes (comma separated)", max_length=255, blank=True)
    price = models.PositiveIntegerField("Price in Rupiah (numbers only)", null=True, blank=True,
                                        help_text="Price of one pack, e.g. 150000. Leave empty to hide the price.")
    pack_grams = models.PositiveIntegerField("Pack size in grams", null=True, blank=True,
                                             help_text="e.g. 120")
    image = models.ImageField(upload_to="products/", blank=True)
    is_active = models.BooleanField("Show on site", default=True)

    def note_list(self):
        return [n.strip() for n in self.notes.split(",") if n.strip()]

    def __str__(self):
        return self.name


class JourneyStep(OrderedLanguageModel):
    image_max_width = 800  # stage photo
    title = models.CharField(max_length=120)
    description = models.TextField()
    image = models.ImageField(upload_to="journey/", blank=True)

    @property
    def step_number(self):
        return f"{self.order:02d}"

    def __str__(self):
        return f"{self.step_number} {self.title}"


class JourneyCard(OrderedLanguageModel):
    """F3: an information card that opens when a visitor taps a journey stage
    (or scans that stage's QR sign). Its language is always its stage's language."""

    TYPES = [
        ("about", "About this stage"),
        ("how", "How it's grown / made"),
        ("fact", "Fun fact"),
        ("try", "Try it here"),
        ("other", "Other"),
    ]

    step = models.ForeignKey(JourneyStep, on_delete=models.CASCADE, related_name="cards", verbose_name="stage")
    card_type = models.CharField("Card type", max_length=10, choices=TYPES, default="about")
    title = models.CharField(max_length=120)
    text = models.TextField()
    image = models.ImageField("Photo (optional)", upload_to="journey/cards/", blank=True)

    image_max_width = 800  # card photo

    class Meta:
        ordering = ["step", "order", "id"]

    def save(self, *args, **kwargs):
        self.language = self.step.language
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


BEANS = [("regular", "Regular"), ("dark", "Dark"), ("excelsa", "Excelsa")]


class QuizQuestion(OrderedLanguageModel):
    question = models.CharField(max_length=255)
    option_regular = models.CharField("Answer for Regular", max_length=160)
    option_dark = models.CharField("Answer for Dark", max_length=160)
    option_excelsa = models.CharField("Answer for Excelsa", max_length=160)

    class Meta(OrderedLanguageModel.Meta):
        verbose_name = "quiz question"

    def options(self):
        return [("regular", self.option_regular), ("dark", self.option_dark), ("excelsa", self.option_excelsa)]

    def __str__(self):
        return self.question


class QuizResult(OrderedLanguageModel):
    bean = models.CharField("Coffee", max_length=10, choices=BEANS)
    name = models.CharField("Personality name", max_length=60)
    coffee = models.CharField("Coffee name", max_length=80,
                              help_text="Shown under the name and used in the WhatsApp message.")
    description = models.TextField()
    video = models.FileField(
        "Video (MP4)", upload_to="quiz/", blank=True, validators=[FileExtensionValidator(["mp4"])],
        help_text="A short looping clip, ideally under 3 MB. Other languages use the English video unless they have their own.")

    class Meta(OrderedLanguageModel.Meta):
        verbose_name = "quiz result"

    def __str__(self):
        return f"{self.name} ({self.get_bean_display()})"


class Statistic(OrderedLanguageModel):
    value = models.CharField(max_length=20)
    label = models.CharField(max_length=80)

    def __str__(self):
        return f"{self.value} {self.label}"


class ContactDetails(models.Model):
    whatsapp_number = models.CharField("WhatsApp number (include country code)", max_length=30, blank=True)
    whatsapp_display = models.CharField("WhatsApp number shown on the site", max_length=40, blank=True)
    email = models.EmailField("Email address", blank=True)
    instagram_handle = models.CharField("Instagram handle (without @)", max_length=80, blank=True)
    location_name = models.CharField("Location name", max_length=120, blank=True)
    location_address = models.CharField("Location address", max_length=255, blank=True)
    # The farm's own Google Maps listing (Place ID ChIJ0c8lXyx52TERapXhX5FwYcw, CID 14727176026159420778).
    # Empty = built from the location name and address above.
    maps_link = models.URLField(
        "Google Maps link", max_length=300, blank=True,
        help_text="Opens the map app. Empty = search for the name and address above.")
    maps_embed = models.URLField(
        "Google Maps embed URL", max_length=500, blank=True,
        help_text="Google Maps > Share > Embed a map > copy only the src=\"...\" URL. Empty = built from the name and address.")
    google_review_url = models.URLField(
        "Google review link", max_length=300, blank=True,
        help_text="Google Business Profile > Ask for reviews. Empty = no review card.")
    quiz_whatsapp_message = models.CharField(
        "Quiz: WhatsApp message (English)", max_length=255, blank=True,
        default="Hi! I took the coffee personality quiz and I'd like to buy {coffee} beans.",
        help_text="Filled in for the visitor after the quiz, in every language; they still press Send themselves. "
                  "{coffee} becomes the English coffee name of their result. Empty = WhatsApp opens with no message.")
    updated_at = models.DateTimeField(auto_now=True)

    def _query(self):
        from urllib.parse import quote_plus

        query = ", ".join(part for part in (self.location_name, self.location_address) if part)
        return quote_plus(query) if query else ""

    @property
    def google_maps_url(self):
        if self.maps_link:
            return self.maps_link
        query = self._query()
        return f"https://www.google.com/maps/search/?api=1&query={query}" if query else ""

    @property
    def maps_embed_url(self):
        if self.maps_embed:
            return self.maps_embed
        query = self._query()
        return f"https://www.google.com/maps?q={query}&output=embed" if query else ""

    def __str__(self):
        return "Contact details"


class PublishLog(models.Model):
    """One row each time someone presses Publish in the dashboard."""

    created_at = models.DateTimeField(auto_now_add=True)
    user = models.CharField(max_length=150, blank=True)
    ok = models.BooleanField(default=False)
    message = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
