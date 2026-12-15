"""Run with: python manage.py test"""
import os
import shutil
import tempfile
from datetime import date
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import TestCase, override_settings

from site_content.models import (
    AboutFeature, ContactDetails, Hero, JourneyCard, JourneyStep, Product, PublishLog, SiteText,
)

from site_content.templatetags.site_tags import rupiah

from .sections import LIST, SINGLE


class DashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.admin)

    def test_login_required(self):
        self.client.logout()
        resp = self.client.get("/dashboard/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/dashboard/login/", resp["Location"])

    def test_every_page_opens(self):
        urls = ["/dashboard/", "/dashboard/contact/", "/dashboard/publish/", "/dashboard/account/"]
        for slug in SINGLE:
            urls += [f"/dashboard/edit/{slug}/?lang=en", f"/dashboard/edit/{slug}/?lang=id"]
        step = JourneyStep.objects.get(language="id", order=2)
        for slug, cfg in LIST.items():
            extra = f"&parent={step.pk}" if cfg.get("parent") else ""
            urls += [f"/dashboard/list/{slug}/?lang=en{extra}", f"/dashboard/list/{slug}/new/?lang=id{extra}"]
        urls.append(f"/dashboard/list/products/{Product.objects.first().pk}/")
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_edit_single(self):
        data = {f: getattr(Hero.objects.get(language="en"), f) for f in SINGLE["hero"]["fields"] if f != "image"}
        data.update(title="New title", lang="en")
        self.client.post("/dashboard/edit/hero/?lang=en", data)
        self.assertEqual(Hero.objects.get(language="en").title, "New title")

    def test_hero_buttons_are_not_owner_editable(self):
        response = self.client.get("/dashboard/edit/hero/?lang=en")
        self.assertNotIn("cta_products", response.context["form"].fields)
        self.assertNotIn("cta_whatsapp", response.context["form"].fields)

    def test_owner_can_edit_contact_details(self):
        response = self.client.post("/dashboard/contact/", {
            "whatsapp_number": "+62 812-3456-7890",
            "whatsapp_display": "+62 812-3456-7890",
            "email": "owner@example.com",
            "instagram_handle": "kopisangit",
            "location_name": "Kopi Sangit Farm",
            "location_address": "Bintan, Indonesia",
        })
        self.assertEqual(response.status_code, 302)
        details = ContactDetails.objects.get(pk=1)
        self.assertEqual(details.email, "owner@example.com")
        self.assertEqual(
            details.google_maps_url,
            "https://www.google.com/maps/search/?api=1&query=Kopi+Sangit+Farm%2C+Bintan%2C+Indonesia",
        )

    def test_add_move_delete(self):
        self.client.post("/dashboard/list/about-features/new/?lang=en",
                         {"icon": "*", "title": "Fifth", "description": "x", "lang": "en"})
        new = AboutFeature.objects.get(title="Fifth")
        self.assertEqual(new.order, 5)
        self.client.post(f"/dashboard/list/about-features/{new.pk}/up/")
        new.refresh_from_db()
        self.assertEqual(new.order, 4)
        first = JourneyStep.objects.get(language="en", order=1)
        self.client.post(f"/dashboard/list/journey/{first.pk}/delete/")
        self.assertEqual(list(JourneyStep.objects.filter(language="en").values_list("order", flat=True)), [1, 2, 3])

    def test_edit_product_price(self):
        product = Product.objects.get(language="en", order=1)
        data = {f: getattr(product, f) for f in LIST["products"]["fields"] if f not in ("image", "price", "pack_grams")}
        data.update(price=150000, pack_grams=120, lang="en")
        self.client.post(f"/dashboard/list/products/{product.pk}/", data)
        product.refresh_from_db()
        self.assertEqual((product.price, product.pack_grams), (150000, 120))

    def test_unknown_language_and_section(self):
        self.assertEqual(self.client.get("/dashboard/edit/hero/?lang=xx").status_code, 404)
        self.assertEqual(self.client.get("/dashboard/list/nope/").status_code, 404)


class PublicSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)

    def test_pages(self):
        en = self.client.get("/")
        self.assertContains(en, "From Farm to Cup")
        self.assertContains(en, "Visit us to buy in person, or contact us online.")
        self.assertNotContains(en, "export-card")
        self.assertContains(en, 'href="static/css/site.css"')
        idn = self.client.get("/id/")
        self.assertContains(idn, "Dari Kebun ke Cangkir")
        self.assertContains(idn, 'href="../static/css/site.css"')
        self.assertEqual(self.client.get("/xx/").status_code, 404)

    def test_each_language_has_own_title_and_map_link(self):
        pages = {
            "/": ("Pure Coffee Powder from Our Own Farm", "Google Maps &rarr;"),
            "/id/": ("Kopi Bubuk Murni dari Kebun Sendiri", "Buka di Google Maps &rarr;"),
            "/zh/": ("自家农场的纯咖啡粉", "在 Google 地图中打开 &rarr;"),
            "/ko/": ("자체 농장에서 만든 순수 커피 파우더", "Google 지도에서 보기 &rarr;"),
        }
        for url, (title, map_link) in pages.items():
            with self.subTest(url=url):
                page = self.client.get(url)
                self.assertContains(page, f"<title>Kopi Sangit - Bawah Langit | {title}</title>")
                self.assertContains(page, map_link)

    def test_indonesian_page_has_no_english_product_text(self):
        page = self.client.get("/id/products/")
        for english in ("Medium Roast", "Dark Roast", "Dark Chocolate", "Smoky", "Fruity", "Wine-like", "Signature"):
            with self.subTest(english=english):
                self.assertNotContains(page, english)

    def test_hidden_product(self):
        Product.objects.filter(name="Kopi Sangit Dark").update(is_active=False)
        self.assertNotContains(self.client.get("/products/"), "Kopi Sangit Dark")

    def test_product_prices_show_in_every_language(self):
        expected = {
            "/products/": ("Beans", "Powder", "Rp150,000</span> per 120 g pack", "Rp180,000</span> per 150 g pack"),
            "/id/products/": ("Biji", "Bubuk", "Rp150.000</span> per kemasan 120 g", "Rp180.000</span> per kemasan 150 g"),
            "/zh/products/": ("咖啡豆", "咖啡粉", "Rp150,000</span> 每包 120 克", "Rp180,000</span> 每包 150 克"),
            "/ko/products/": ("원두", "파우더", "Rp150,000</span> (120g 1팩 기준)", "Rp180,000</span> (150g 1팩 기준)"),
        }
        for url, (beans, powder, regular, excelsa) in expected.items():
            with self.subTest(url=url):
                page = self.client.get(url)
                self.assertContains(page, f"<dt>{beans}</dt>", count=3)
                self.assertContains(page, f"<dt>{powder}</dt>", count=3)
                self.assertContains(page, regular, count=4)  # Regular + Dark, beans + powder
                self.assertContains(page, excelsa, count=2)
                self.assertNotContains(page, "kg")

    def test_no_price_shows_nothing(self):
        Product.objects.update(price=None)
        self.assertNotContains(self.client.get("/products/"), "product-card__prices")

    def test_home_links_to_products_page(self):
        pages = {
            "/": ("products/", "View Products"),
            "/id/": ("../id/products/", "Lihat Produk"),
            "/zh/": ("../zh/products/", "查看产品"),
            "/ko/": ("../ko/products/", "제품 보기"),
        }
        for url, (href, label) in pages.items():
            with self.subTest(url=url):
                page = self.client.get(url)
                self.assertContains(page, f'<a href="{href}" class="btn btn--solid">{label} &rarr;</a>')
                self.assertNotContains(page, "product-card")

    def test_products_page_in_every_language(self):
        pages = {
            "/products/": ("../static/css/site.css", "../#tentang", "../id/products/"),
            "/id/products/": ("../../static/css/site.css", "../../id/#tentang", "../../zh/products/"),
            "/zh/products/": ("../../static/css/site.css", "../../zh/#tentang", "../../products/"),
            "/ko/products/": ("../../static/css/site.css", "../../ko/#tentang", "../../id/products/"),
        }
        for url, (css, about, other_lang) in pages.items():
            with self.subTest(url=url):
                page = self.client.get(url)
                self.assertContains(page, 'class="product-card"', count=3)
                self.assertContains(page, "products__persona--beanie")
                self.assertContains(page, "products__persona--noir")
                self.assertContains(page, "products__persona--flora")
                self.assertContains(page, f'href="{css}"')
                self.assertContains(page, f'href="{about}"')
                self.assertContains(page, f'href="{other_lang}"')
        self.assertEqual(self.client.get("/xx/products/").status_code, 404)

    def test_rupiah_format(self):
        self.assertEqual(rupiah(150000), "Rp150,000")
        self.assertEqual(rupiah(1250000, "id"), "Rp1.250.000")
        self.assertEqual(rupiah(None), "")

    def test_build_static_and_local_publish(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            with override_settings(STATIC_BUILD_DIR=tmp / "dist", BASE_DIR=tmp, GITHUB_REPO="", GITHUB_DISPATCH_TOKEN=""):
                from dashboard.publish import publish
                ok, _ = publish("test")
                self.assertTrue(ok)
            self.assertTrue((tmp / "dist" / "index.html").exists())
            self.assertTrue((tmp / "dist" / "id" / "index.html").exists())
            self.assertTrue((tmp / "dist" / "products" / "index.html").exists())
            self.assertTrue((tmp / "dist" / "id" / "products" / "index.html").exists())
            self.assertTrue((tmp / "dist" / ".nojekyll").exists())
            self.assertTrue((tmp / "content" / "content.json").exists())
            self.assertEqual(PublishLog.objects.filter(ok=True).count(), 1)
        finally:
            shutil.rmtree(tmp)

    def test_build_static_copies_cloud_photos_and_links_them_locally(self):
        cloud = {**settings.STORAGES, "default": {
            "BACKEND": "django.core.files.storage.InMemoryStorage",
            "OPTIONS": {"base_url": "https://bucket.example.com/"},
        }}
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        with override_settings(STORAGES=cloud):
            from django.core.files.storage import default_storage
            default_storage.save("products/cloud.webp", ContentFile(b"webp-bytes"))
            product = Product.objects.filter(language="en").order_by("order").first()
            Product.objects.filter(pk=product.pk).update(image="products/cloud.webp")
            call_command("build_static", out=str(out), stdout=StringIO())
        html = (out / "products" / "index.html").read_text(encoding="utf-8")
        self.assertIn('src="../media/products/cloud.webp"', html)
        self.assertNotIn("bucket.example.com", html)
        self.assertEqual((out / "media" / "products" / "cloud.webp").read_bytes(), b"webp-bytes")

    def test_upload_media_copies_missing_photos_to_cloud_once(self):
        cloud = {**settings.STORAGES, "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"}}
        with override_settings(STORAGES=cloud):
            from django.core.files.storage import default_storage
            out = StringIO()
            call_command("upload_media", stdout=out)
            self.assertTrue(default_storage.exists("logo.png"))
            self.assertTrue(default_storage.exists("products/regular.webp"))
            self.assertIn("0 already in storage", out.getvalue())
            again = StringIO()
            call_command("upload_media", stdout=again)
            self.assertIn("0 uploaded", again.getvalue())


class ImageOptimisationTests(TestCase):
    """F8: photos are stored as WebP, no wider than the model's image_max_width."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.media = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.media)
        override = override_settings(MEDIA_ROOT=self.media)
        override.enable()
        self.addCleanup(override.disable)

    @staticmethod
    def jpeg(width, height):
        from io import BytesIO

        from PIL import Image
        buf = BytesIO()
        Image.new("RGB", (width, height), (120, 70, 30)).save(buf, "JPEG")
        return buf.getvalue()

    def test_dashboard_upload_is_converted(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        self.client.force_login(self.admin)
        product = Product.objects.get(language="en", name="Kopi Sangit Dark")
        resp = self.client.post(f"/dashboard/list/products/{product.pk}/", {
            "name": product.name, "badge": product.badge, "roast_level": product.roast_level,
            "description": product.description, "notes": product.notes, "is_active": "on",
            "image": SimpleUploadedFile("Phone Photo.JPG", self.jpeg(3000, 2000), content_type="image/jpeg"),
        })
        self.assertEqual(resp.status_code, 302)
        product.refresh_from_db()
        self.assertTrue(product.image.name.startswith("products/"), product.image.name)
        self.assertTrue(product.image.name.endswith(".webp"), product.image.name)
        with Image.open(self.media / product.image.name) as im:
            self.assertEqual((im.format, im.size), ("WEBP", (800, 533)))

    def test_small_upload_is_not_enlarged(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        step = JourneyStep.objects.get(language="en", order=1)
        step.image = SimpleUploadedFile("small.jpg", self.jpeg(300, 200))
        step.save()
        with Image.open(self.media / step.image.name) as im:
            self.assertEqual(im.size, (300, 200))

    def test_optimize_images_command(self):
        from PIL import Image
        (self.media / "hero").mkdir()
        (self.media / "hero" / "old.jpg").write_bytes(self.jpeg(2500, 1400))
        Hero.objects.update(image="hero/old.jpg")  # both languages share one file
        call_command("optimize_images", "--delete-originals", stdout=open(os.devnull, "w"))
        self.assertEqual(set(Hero.objects.values_list("image", flat=True)), {"hero/old.webp"})
        self.assertFalse((self.media / "hero" / "old.jpg").exists())
        with Image.open(self.media / "hero" / "old.webp") as im:
            self.assertEqual(im.size[0], 1920)
        call_command("optimize_images", stdout=open(os.devnull, "w"))  # second run changes nothing
        self.assertEqual(set(Hero.objects.values_list("image", flat=True)), {"hero/old.webp"})

    def test_public_page_lazy_loads_below_the_fold(self):
        html = self.client.get("/").content.decode()
        self.assertIn('fetchpriority="high"', html)
        self.assertIn('hero/hero.webp', html)
        self.assertNotIn('.jpg"', html)
        products = self.client.get("/products/").content.decode()
        for page, marker in ((html, 'class="contact-card__icon"'), (html, 'class="contact-section__bg"'), (products, 'alt="Kopi Sangit Dark"')):
            tag = page[page.rindex("<img", 0, page.index(marker)):]
            self.assertIn('loading="lazy"', tag[:tag.index(">")], marker)


class ContactSectionTests(TestCase):
    """F6: contact, map, opening hours, review link and footer in one section over a photo."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)

    def contact_html(self, url="/"):
        html = self.client.get(url).content.decode()
        return html[html.index('<footer id="kontak"'):html.index("</footer>")]

    def test_one_section_replaces_contact_and_footer(self):
        html = self.client.get("/").content.decode()
        self.assertEqual(html.count("<footer"), 1)
        self.assertNotIn('class="footer', html)
        section = self.contact_html()
        self.assertIn("Get in Touch", section)
        self.assertIn('media/journey/quote.webp', section)  # default background
        self.assertIn(f"© {date.today().year} Kopi Sangit", section)
        self.assertIn('href="#produk"', section)  # menu links moved into the bottom line
        self.assertIn("https://wa.me/", section)

    def test_four_cards_with_review_last(self):
        section = self.contact_html()
        keys = [k for k in ("whatsapp", "email", "instagram", "review") if f"contact-card--{k}" in section]
        self.assertEqual(keys, ["whatsapp", "email", "instagram", "review"])
        order = [section.index(f"contact-card--{k}") for k in keys]
        self.assertEqual(order, sorted(order))
        # by default the card opens Google's review form for the farm's listing
        self.assertIn("writereview?placeid=ChIJ0c8lXyx52TERapXhX5FwYcw", section)

    def test_map_pins_the_farm_in_the_page_language(self):
        en, idn = self.contact_html("/"), self.contact_html("/id/")
        self.assertIn('src="https://maps.google.com/maps?cid=14727176026159420778&amp;output=embed&amp;hl=en"', en)
        self.assertIn("cid=14727176026159420778&amp;output=embed&amp;hl=id", idn)
        self.assertNotIn("map__address", en)  # the map replaces the written address
        self.assertIn('href="https://www.google.com/maps?cid=14727176026159420778"', en)

    def test_address_shown_when_no_map(self):
        ContactDetails.objects.filter(pk=1).update(maps_embed="", location_name="", location_address="")
        section = self.contact_html()
        self.assertNotIn("<iframe", section)
        self.assertIn("map__address", section)

    def test_review_card_link_override_and_translated(self):
        ContactDetails.objects.filter(pk=1).update(google_review_url="https://g.page/r/example/review")
        en, idn = self.contact_html("/"), self.contact_html("/id/")
        self.assertIn("https://g.page/r/example/review", en)
        self.assertIn("Google Review", en)
        self.assertIn("Rate your visit", en)
        self.assertIn("Ulasan Google", idn)
        self.assertIn("Beri ulasan", idn)

    def test_opening_hours_hidden_until_filled_in(self):
        self.assertNotIn("Opening Hours", self.contact_html())
        self.assertIn("contact-info--no-hours", self.contact_html())
        SiteText.objects.filter(language="id").update(opening_hours="Setiap hari 08:00 – 17:00\n\nLibur Idul Fitri\n")
        idn = self.contact_html("/id/")
        self.assertIn("Jam Buka", idn)
        self.assertIn("<li>Setiap hari 08:00 – 17:00</li><li>Libur Idul Fitri</li>", idn)
        self.assertNotIn("contact-info--no-hours", idn)

    def test_owner_background_photo(self):
        SiteText.objects.filter(language="en").update(contact_image="contact/farm.webp")
        self.assertIn('src="media/contact/farm.webp"', self.contact_html())

    def test_dashboard_lists_review_link(self):
        admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)
        self.client.force_login(admin)
        self.assertContains(self.client.get("/dashboard/contact/"), 'name="google_review_url"')
        page = self.client.get("/dashboard/edit/page-text/?lang=id")
        for field in ("contact_image", "opening_hours", "review_title", "hours_title"):
            self.assertContains(page, f'name="{field}"')


class JourneyCardTests(TestCase):
    """F3: tapping a stage opens its cards; the owner manages the cards per stage."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.admin)
        self.step = JourneyStep.objects.get(language="id", order=2)
        self.cards_url = f"/dashboard/list/journey-cards/?parent={self.step.pk}"

    def add_card(self, title, card_type="fact", text="Teks kartu."):
        return self.client.post(f"/dashboard/list/journey-cards/new/?lang=id&parent={self.step.pk}",
                                {"card_type": card_type, "title": title, "text": text, "parent": self.step.pk})

    def test_add_cards_to_one_stage(self):
        resp = self.add_card("Biji jantan")
        self.assertRedirects(resp, f"/dashboard/list/journey-cards/?lang=id&parent={self.step.pk}",
                             fetch_redirect_response=False)
        self.add_card("Musim panen", card_type="how")
        cards = list(JourneyCard.objects.filter(step=self.step))
        self.assertEqual([(c.title, c.order, c.language) for c in cards],
                         [("Biji jantan", 1, "id"), ("Musim panen", 2, "id")])
        page = self.client.get(self.cards_url)
        self.assertContains(page, "Biji jantan")
        self.assertContains(page, "Fun fact")  # type shown by its label, not 'fact'
        self.assertContains(self.client.get("/dashboard/list/journey/?lang=id"), "Cards (2)")

    def test_order_is_per_stage(self):
        other = JourneyStep.objects.get(language="id", order=3)
        JourneyCard.objects.create(step=other, title="Di tahap lain", text="x", order=1)
        self.add_card("Pertama")
        self.add_card("Kedua")
        second = JourneyCard.objects.get(title="Kedua")
        self.client.post(f"/dashboard/list/journey-cards/{second.pk}/up/")
        self.assertEqual(list(JourneyCard.objects.filter(step=self.step).values_list("title", flat=True)),
                         ["Kedua", "Pertama"])
        self.client.post(f"/dashboard/list/journey-cards/{second.pk}/delete/")
        self.assertEqual(list(JourneyCard.objects.filter(step=self.step).values_list("title", "order")),
                         [("Pertama", 1)])
        self.assertEqual(JourneyCard.objects.get(title="Di tahap lain").order, 1)

    def test_cards_list_without_stage_goes_back_to_steps(self):
        self.assertRedirects(self.client.get("/dashboard/list/journey-cards/"), "/dashboard/list/journey/",
                             fetch_redirect_response=False)
        self.assertEqual(self.client.get("/dashboard/list/journey-cards/new/").status_code, 404)

    def test_public_page_shows_stage_panels(self):
        self.add_card("Biji jantan", text="Satu biji bulat.")
        html = self.client.get("/id/").content.decode()
        for n in range(1, 5):
            self.assertIn(f'id="stage-{n}"', html)                         # QR address
            self.assertIn(f'aria-controls="stage-{n}"', html)              # tile opens it
        self.assertIn('id="step-02"', html)                                # old address still there
        self.assertIn("1 kartu", html)
        self.assertIn("Tahap 2 / 4", html)
        panel = html[html.index('id="stage-2"'):html.index('id="stage-3"')]
        self.assertIn("Tentang tahap ini", panel)                          # stage description comes first
        self.assertIn("Fakta menarik", panel)                              # card type label in Indonesian
        self.assertIn("Satu biji bulat.", panel)
        self.assertIn('href="#stage-1"', panel)
        self.assertIn('href="#stage-3"', panel)
        en = self.client.get("/").content.decode()
        self.assertNotIn("Biji jantan", en)                                # cards are per language
        self.assertNotIn("cards &rsaquo;", en)

    def test_cards_are_exported_and_deleted_with_their_stage(self):
        self.add_card("Biji jantan")
        from dashboard.sections import ALL_MODELS
        from site_content.management.commands.export_content import MODELS
        self.assertIn(JourneyCard, ALL_MODELS)
        self.assertIn("site_content.JourneyCard", MODELS)
        self.step.delete()
        self.assertFalse(JourneyCard.objects.exists())
