"""Run with: python manage.py test"""
import shutil
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings

from site_content.models import AboutFeature, ContactDetails, Hero, JourneyStep, Product, PublishLog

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
        for slug in LIST:
            urls += [f"/dashboard/list/{slug}/?lang=en", f"/dashboard/list/{slug}/new/?lang=id"]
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
        page = self.client.get("/id/")
        for english in ("Medium Roast", "Dark Roast", "Dark Chocolate", "Smoky", "Fruity", "Wine-like", "Signature"):
            with self.subTest(english=english):
                self.assertNotContains(page, english)

    def test_hidden_product(self):
        Product.objects.filter(name="Kopi Sangit Dark").update(is_active=False)
        self.assertNotContains(self.client.get("/"), "Kopi Sangit Dark")

    def test_build_static_and_local_publish(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            with override_settings(STATIC_BUILD_DIR=tmp / "dist", BASE_DIR=tmp, GITHUB_REPO="", GITHUB_DISPATCH_TOKEN=""):
                from dashboard.publish import publish
                ok, _ = publish("test")
                self.assertTrue(ok)
            self.assertTrue((tmp / "dist" / "index.html").exists())
            self.assertTrue((tmp / "dist" / "id" / "index.html").exists())
            self.assertTrue((tmp / "dist" / ".nojekyll").exists())
            self.assertTrue((tmp / "content" / "content.json").exists())
            self.assertEqual(PublishLog.objects.filter(ok=True).count(), 1)
        finally:
            shutil.rmtree(tmp)
