import re
from pathlib import PurePosixPath

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify

from .images import MAX_UPLOAD_MB, to_webp, too_many_pixels, webp_name

LANGUAGE_CHOICES = [(code, label) for code, label in settings.SITE_LANGUAGES]


BEANS = [("regular", "Regular"), ("dark", "Dark"), ("excelsa", "Excelsa")]


class OptimizedImagesModel(models.Model):

    image_max_width = 1600

    class Meta:
        abstract = True

    def clean_fields(self, exclude=None):
        too_big = {}
        for field in self._meta.fields:
            if isinstance(field, models.FileField) and field.name not in (exclude or ()):
                file = getattr(self, field.name)
                if file and not file._committed and file.size > MAX_UPLOAD_MB * 1024 * 1024:
                    size = file.size / (1024 * 1024)
                    too_big[field.name] = [f"This file is {size:.0f} MB. Please upload a file under {MAX_UPLOAD_MB} MB."]
                elif file and not file._committed and isinstance(field, models.ImageField):
                    message = too_many_pixels(file)
                    if message:
                        too_big[field.name] = [message]
        try:
            super().clean_fields(exclude)
        except ValidationError as e:
            too_big = e.update_error_dict(too_big)
        if too_big:
            raise ValidationError(too_big)

    def save(self, *args, **kwargs):
        for field in self._meta.fields:
            if isinstance(field, models.ImageField):
                file = getattr(self, field.name)
                if file and not file._committed:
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


class SiteText(LanguageModel):

    seo_title = models.CharField("Browser tab title", max_length=120, default="")

    nav_about = models.CharField("Menu: about", max_length=60)
    nav_products = models.CharField("Menu: products", max_length=60)
    nav_journey = models.CharField("Menu: plantation / journey", max_length=60)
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
    quiz_back = models.CharField("Quiz page: previous question button", max_length=60, default="Previous question")
    activities_title = models.CharField("Activities page: title", max_length=120, default="Activities at the Farm")
    activities_intro = models.TextField("Activities page: intro", blank=True,
                                        default="Things you can do when you visit our plantation.")
    activities_note = models.CharField("Activities page: caption under the cards", max_length=200,
                                       default="Inquiries can be made on site.")
    activities_read_more = models.CharField("Activities page: read more link", max_length=60, default="Read more…")
    activities_close = models.CharField("Activities page: close button of the pop-up", max_length=40, default="Close")
    scroll_label = models.CharField("Scroll hint under the banner", max_length=30)

    tagline = models.CharField("Gold quote strip", max_length=255)

    products_eyebrow = models.CharField("Products: small heading", max_length=80)
    products_title = models.CharField("Products: title", max_length=120)
    products_description = models.TextField("Products: intro")
    export_description = models.TextField("Products: buying info", blank=True, default="")
    products_cta = models.CharField("Products: order button", max_length=60)
    products_beans_label = models.CharField("Products: 'Beans' label", max_length=40, blank=True, default="")
    products_powder_label = models.CharField("Products: 'Powder' label", max_length=40, blank=True, default="")
    products_pack_label = models.CharField("Products: pack size wording", max_length=60, blank=True, default="",
                                           help_text="Shown after each price. {grams} becomes the pack size.")

    journey_eyebrow = models.CharField("Journey: small heading", max_length=80)
    journey_title = models.CharField("Journey: title", max_length=120)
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

    image_max_width = 1920

    class Meta:
        verbose_name = "page text"
        constraints = [models.UniqueConstraint(fields=["language"], name="sitetext_one_per_language")]

    def __str__(self):
        return f"Page text ({self.language})"


class Hero(LanguageModel):
    image_max_width = 1920
    badge = models.CharField(max_length=120)
    title = models.CharField(max_length=120)
    subtitle = models.CharField(max_length=120)
    description = models.TextField()
    image = models.ImageField(upload_to="hero/", blank=True)
    cta_products = models.CharField("Button 1 (scroll to products)", max_length=60)
    cta_whatsapp = models.CharField("Button 2 (activities page)", max_length=60)

    class Meta:
        verbose_name = "hero banner"
        constraints = [models.UniqueConstraint(fields=["language"], name="hero_one_per_language")]

    def __str__(self):
        return f"Hero ({self.language})"


class About(LanguageModel):
    image_max_width = 1200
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
    image_max_width = 1600
    quote = models.TextField()
    author = models.CharField(max_length=120)
    image = models.ImageField(upload_to="journey/", blank=True)

    class Meta:
        verbose_name = "journey quote"
        constraints = [models.UniqueConstraint(fields=["language"], name="quote_one_per_language")]

    def __str__(self):
        return f"Journey quote ({self.language})"


class AboutFeature(OrderedLanguageModel):
    icon = models.CharField("Icon (emoji)", max_length=8)
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=160)

    def __str__(self):
        return self.title


class Product(OrderedLanguageModel):
    image_max_width = 800
    name = models.CharField(max_length=120)
    bean = models.CharField("Coffee", max_length=10, choices=BEANS, blank=True,
                            help_text="Other languages show the English persona video of the same coffee "
                                      "unless they have their own.")
    badge = models.CharField(max_length=40, blank=True)
    roast_level = models.CharField(max_length=60)
    description = models.TextField()
    notes = models.CharField("Tasting notes (comma separated)", max_length=255, blank=True)
    price = models.PositiveIntegerField("Beans price", null=True, blank=True,
                                        help_text="Price of one pack of beans in Rupiah, e.g. 150.000. "
                                                  "Leave empty if this coffee isn't sold as beans.")
    powder_price = models.PositiveIntegerField("Powder price", null=True, blank=True,
                                               help_text="Price of one pack of powder in Rupiah, e.g. 150.000. "
                                                         "Leave empty if this coffee isn't sold as powder.")
    pack_grams = models.PositiveIntegerField("Pack size in grams", null=True, blank=True,
                                             help_text="e.g. 120")
    image = models.ImageField(upload_to="products/", blank=True)
    persona_video = models.FileField(
        "Persona video (MP4)", upload_to="products/personas/", blank=True,
        validators=[FileExtensionValidator(["mp4"])],
        help_text="A short looping clip shown on top of the card, ideally under 3 MB. Leave empty for no persona.")
    is_active = models.BooleanField("Show on site", default=True)

    def note_list(self):
        return [n.strip() for n in self.notes.split(",") if n.strip()]

    def __str__(self):
        return self.name


LINK_NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_NAME_MAX = 40
PAGE_IDS = {"hamburger", "kebun", "kontak", "kuis", "mobile-menu", "navbar", "produk", "tentang"}
OLD_LINK_PATTERN = re.compile(r"^(?:stage|step)-")
LINK_NAME_WARNING = ("Changing the link name changes this stage's web address. QR codes already printed for this "
                     "stage will stop opening it — you'll need a new QR code.")


def link_name_from(text):
    return slugify(text)[:LINK_NAME_MAX].strip("-")


class JourneyStep(OrderedLanguageModel):
    image_max_width = 800
    title = models.CharField(max_length=120)
    slug = models.CharField(
        "Link name", max_length=LINK_NAME_MAX, blank=True,
        help_text="The end of this stage's web address, e.g. coffee-bushes. Small letters, numbers and dashes only. "
                  "Leave empty to make one from the title.")
    legacy_number = models.PositiveIntegerField(null=True, blank=True, editable=False)
    description = models.TextField()
    image = models.ImageField(upload_to="journey/", blank=True)

    class Meta(OrderedLanguageModel.Meta):
        constraints = [models.UniqueConstraint(fields=["language", "slug"], condition=~models.Q(slug=""),
                                               name="journeystep_unique_link_name")]

    @property
    def step_number(self):
        return f"{self.order:02d}"

    def _name_taken(self, name):
        others = JourneyStep.objects.filter(language=self.language, slug=name).exclude(pk=self.pk)
        return name in PAGE_IDS or bool(OLD_LINK_PATTERN.match(name)) or others.exists()

    def suggested_slug(self):
        english = ""
        if self.language != "en":
            match = JourneyStep.objects.filter(language="en", order=self.order).exclude(slug="").first()
            english = match.slug if match else ""
        if english and not self._name_taken(english):
            return english
        base = link_name_from(self.title)
        if not base or base in PAGE_IDS or OLD_LINK_PATTERN.match(base):
            base = english or f"stage{self.order or ''}"
        name, n = base, 2
        while self._name_taken(name):
            suffix = f"-{n}"
            name = base[:LINK_NAME_MAX - len(suffix)].strip("-") + suffix
            n += 1
        return name

    def clean(self):
        super().clean()
        self.slug = re.sub(r"\s+", "-", (self.slug or "").strip().lower())
        if not self.slug:
            self.slug = self.suggested_slug()
        elif not LINK_NAME_PATTERN.match(self.slug):
            raise ValidationError({"slug": "Use only small letters (a-z), numbers and dashes, e.g. coffee-bushes."})
        elif OLD_LINK_PATTERN.match(self.slug):
            raise ValidationError({"slug": "Names starting with “stage-” or “step-” are kept for the old QR codes. "
                                           "Please choose another name."})
        elif self.slug in PAGE_IDS:
            raise ValidationError({"slug": f"“{self.slug}” is already used by another part of the page. "
                                           "Please choose another name."})
        elif self._name_taken(self.slug):
            raise ValidationError({"slug": "Another stage in this language already uses this link name."})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.suggested_slug()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.step_number} {self.title}"


class JourneyCard(OrderedLanguageModel):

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

    image_max_width = 800

    class Meta:
        ordering = ["step", "order", "id"]

    def save(self, *args, **kwargs):
        self.language = self.step.language
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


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
        constraints = [
            models.UniqueConstraint(fields=["language", "bean"], name="quiz_result_once_per_coffee"),
        ]

    def clean(self):
        super().clean()
        taken = QuizResult.objects.filter(language=self.language, bean=self.bean).exclude(pk=self.pk)
        if self.bean and taken.exists():
            raise ValidationError({"bean": f"{self.get_bean_display()} already has a quiz result in "
                                           f"{self.get_language_display()}. Change that one instead."})

    def __str__(self):
        return f"{self.name} ({self.get_bean_display()})"


class Activity(OrderedLanguageModel):
    image_max_width = 800
    title = models.CharField(max_length=120)
    price = models.CharField("Price", max_length=120, blank=True,
                             help_text="Shown exactly as written, e.g. IDR 200K for 20 minutes. Leave empty to hide the price.")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="activities/", blank=True)
    is_active = models.BooleanField("Show on site", default=True)

    class Meta(OrderedLanguageModel.Meta):
        verbose_name = "activity"
        verbose_name_plural = "activities"

    def __str__(self):
        return self.title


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

    created_at = models.DateTimeField(auto_now_add=True)
    user = models.CharField(max_length=150, blank=True)
    ok = models.BooleanField(default=False)
    message = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

