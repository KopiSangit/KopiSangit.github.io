"""
Content shown on the public one-page site.

Like the Laravel version, every piece of text is stored once per language
(`language` = "en" / "id"). Contact details (WhatsApp, email, Instagram,
location) are shared across languages and stored in ContactDetails.
"""
from django.conf import settings
from django.db import models

LANGUAGE_CHOICES = [(code, label) for code, label in settings.SITE_LANGUAGES]


class LanguageModel(models.Model):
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
    scroll_label = models.CharField("Scroll hint under the banner", max_length=30)

    tagline = models.CharField("Gold quote strip", max_length=255)

    products_eyebrow = models.CharField("Products: small heading", max_length=80)
    products_title = models.CharField("Products: title", max_length=120)
    products_description = models.TextField("Products: intro")
    products_cta = models.CharField("Products: order button", max_length=60)

    journey_eyebrow = models.CharField("Journey: small heading", max_length=80)
    journey_title = models.CharField("Journey: title", max_length=120)

    export_eyebrow = models.CharField("Export: small heading", max_length=80)
    export_title = models.CharField("Export: title", max_length=120)
    export_description = models.TextField("Export: intro")

    contact_eyebrow = models.CharField("Contact: small heading", max_length=80)
    contact_title = models.CharField("Contact: title", max_length=120)
    contact_description = models.TextField("Contact: intro")
    map_title = models.CharField("Contact: map heading", max_length=80)
    map_link_label = models.CharField("Contact: map link", max_length=60, default="")

    footer_tagline = models.CharField("Footer: tagline under the name", max_length=80)
    footer_description = models.TextField("Footer: description")
    footer_nav_title = models.CharField("Footer: links heading", max_length=60)
    footer_contact_title = models.CharField("Footer: contact heading", max_length=60)
    copyright = models.CharField("Footer: copyright (use {year})", max_length=120)

    class Meta:
        verbose_name = "page text"
        constraints = [models.UniqueConstraint(fields=["language"], name="sitetext_one_per_language")]

    def __str__(self):
        return f"Page text ({self.language})"


class Hero(LanguageModel):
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
    name = models.CharField(max_length=120)
    badge = models.CharField(max_length=40, blank=True)
    roast_level = models.CharField(max_length=60)
    description = models.TextField()
    notes = models.CharField("Tasting notes (comma separated)", max_length=255, blank=True)
    image = models.ImageField(upload_to="products/", blank=True)
    is_active = models.BooleanField("Show on site", default=True)

    def note_list(self):
        return [n.strip() for n in self.notes.split(",") if n.strip()]

    def __str__(self):
        return self.name


class JourneyStep(OrderedLanguageModel):
    title = models.CharField(max_length=120)
    description = models.TextField()
    image = models.ImageField(upload_to="journey/", blank=True)

    @property
    def step_number(self):
        return f"{self.order:02d}"

    def __str__(self):
        return f"{self.step_number} {self.title}"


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
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def google_maps_url(self):
        query = ", ".join(part for part in (self.location_name, self.location_address) if part)
        if not query:
            return ""
        from urllib.parse import quote_plus

        return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"

    @property
    def maps_embed_url(self):
        query = ", ".join(part for part in (self.location_name, self.location_address) if part)
        if not query:
            return ""
        from urllib.parse import quote_plus

        return f"https://www.google.com/maps?q={quote_plus(query)}&output=embed"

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
