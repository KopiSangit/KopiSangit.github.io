import json
import os
import re
import shutil
import tempfile
from unittest import mock
from datetime import date
from io import BytesIO, StringIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.db.models import F
from django.test import SimpleTestCase, TestCase, override_settings

from site_content.models import (
    AboutFeature, Activity, ContactDetails, Hero, JourneyCard, JourneyStep, Product, PublishLog, QuizQuestion, QuizResult,
    SiteText, Statistic,
)

from site_content.templatetags.site_tags import rupiah

from .sections import LIST, PARTS, SINGLE

override_settings(DEEPL_API_KEY="").enable()


AJAX = {"HTTP_X_REQUESTED_WITH": "XMLHttpRequest"}


def form_values(obj, fields):
    data = {}
    for name in fields:
        value = getattr(obj, name)
        if hasattr(value, "name"):
            continue
        if isinstance(value, bool):
            if value:
                data[name] = "on"
            continue
        data[name] = "" if value is None else value
    return data


class EditorClient:
    def ed_get(self, part, lang="en"):
        return self.client.get(f"/dashboard/editor/{part}/?lang={lang}", **AJAX)

    def ed_post(self, part, block, data=None, lang="en"):
        payload = {"lang": lang, "page": "", "block": block, **(data or {})}
        return self.client.post(f"/dashboard/editor/{part}/?lang={lang}", payload, **AJAX)

    def save_item(self, section, obj, data):
        from .sections import SECTION_PARTS
        return self.ed_post(SECTION_PARTS[section], f"item:{section}:{obj.pk}", data, lang=obj.language)


@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False)
class DashboardTests(EditorClient, TestCase):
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
        for url in ["/dashboard/", "/dashboard/publish/", "/dashboard/account/", "/dashboard/editor/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        for part in PARTS:
            for code, _ in settings.SITE_LANGUAGES:
                self.assertEqual(self.ed_get(part, code).status_code, 200, (part, code))

    def test_menu_lists_only_the_editor_overview_publish_and_account(self):
        html = self.client.get("/dashboard/").content.decode()
        nav = html[html.index('class="sidebar__nav"'):html.index("</nav>", html.index('class="sidebar__nav"'))]
        self.assertEqual(re.findall(r">([^<]+)</a>", nav), ["Edit website", "Overview", "Publish", "Account"])
        for gone in ("Page text", "Hero banner", "About features", "Journey steps", "Statistics", "Quiz questions",
                     "Contact details", "/dashboard/list/", "/dashboard/edit/", "/dashboard/contact/"):
            self.assertNotIn(gone, nav)

    def test_old_section_pages_open_the_editor_on_that_part(self):
        product = Product.objects.get(language="id", order=1)
        step = JourneyStep.objects.get(language="ko", order=2)
        card = JourneyCard.objects.create(step=step, language="ko", title="카드", text="x", order=1)
        cases = {
            "/dashboard/list/products/?lang=id": "/dashboard/editor/?lang=id&page=products&part=products",
            f"/dashboard/list/products/{product.pk}/": "/dashboard/editor/?lang=id&page=products&part=products",
            "/dashboard/list/products/new/?lang=zh": "/dashboard/editor/?lang=zh&page=products&part=products",
            "/dashboard/list/activities/?lang=ko": "/dashboard/editor/?lang=ko&page=activities&part=activities",
            "/dashboard/edit/page-text/?lang=id": "/dashboard/editor/?lang=id&part=header",
            "/dashboard/edit/hero/?lang=zh": "/dashboard/editor/?lang=zh&part=hero",
            "/dashboard/edit/journey-quote/": "/dashboard/editor/?lang=en&part=journey",
            "/dashboard/list/about-features/?lang=id": "/dashboard/editor/?lang=id&part=about",
            "/dashboard/list/statistics/": "/dashboard/editor/?lang=en&part=stats",
            "/dashboard/list/quiz-results/?lang=id": "/dashboard/editor/?lang=id&part=quiz",
            f"/dashboard/list/journey-cards/?parent={step.pk}": "/dashboard/editor/?lang=ko&part=journey",
            f"/dashboard/list/journey-cards/{card.pk}/": "/dashboard/editor/?lang=ko&part=journey",
            "/dashboard/list/journey-cards/": "/dashboard/editor/?lang=en&part=journey",
            "/dashboard/contact/": "/dashboard/editor/?lang=en&part=contact",
        }
        for old, new in cases.items():
            with self.subTest(old=old):
                self.assertRedirects(self.client.get(old), new, fetch_redirect_response=False)
        self.assertEqual(self.client.post("/dashboard/contact/", {"email": "x@example.com"}).status_code, 405)
        self.assertEqual(self.client.get(f"/dashboard/list/products/{product.pk}/delete/").status_code, 404)

    def test_edit_single(self):
        data = form_values(Hero.objects.get(language="en"), SINGLE["hero"]["fields"])
        data.update(title="New title")
        self.ed_post("hero", "single:hero", data)
        self.assertEqual(Hero.objects.get(language="en").title, "New title")

    def test_product_price_and_visibility_are_shared_by_every_language(self):
        product = Product.objects.get(language="en", order=2)
        data = {f: getattr(product, f) for f in LIST["products"]["fields"] if f not in ("image", "persona_video", "is_active")}
        data.update(price=99000, pack_grams=250)
        self.save_item("products", product, data)
        names = {}
        for p in Product.objects.filter(order=2):
            self.assertEqual((p.price, p.pack_grams, p.is_active), (99000, 250, False), p.language)
            names[p.language] = p.name
        self.assertEqual(names["id"], "Kopi Sangit Hitam")
        self.assertEqual(Product.objects.filter(order=1, price=99000).count(), 0)

    def test_activity_price_text_stays_per_language(self):
        activity = Activity.objects.get(language="en", order=1)
        others = dict(Activity.objects.filter(order=1).exclude(language="en").values_list("language", "price"))
        data = {f: getattr(activity, f) for f in LIST["activities"]["fields"] if f != "image"}
        data.update(price="IDR 90K per person", is_active="")
        self.save_item("activities", activity, data)
        for a in Activity.objects.filter(order=1).exclude(language="en"):
            self.assertEqual(a.price, others[a.language])
            self.assertFalse(a.is_active)

    def test_hero_buttons_are_not_owner_editable(self):
        self.assertNotContains(self.ed_get("hero"), 'name="cta_products"')

    def test_quiz_text_is_editable_in_every_language(self):
        self.assertContains(self.ed_get("header"), 'name="nav_quiz"')
        self.assertContains(self.ed_get("quiz"), 'name="quiz_title"')
        labels = set(SiteText.objects.values_list("nav_quiz", flat=True))
        self.assertEqual(len(labels), len(settings.SITE_LANGUAGES))

    def test_quiz_back_button_text_is_editable(self):
        self.assertContains(self.ed_get("quiz"), 'name="quiz_back"')
        self.assertEqual(SiteText.objects.get(language="ko").quiz_back, "이전 질문")

    def test_page_text_is_created_for_a_language_that_has_none(self):
        SiteText.objects.filter(language="ko").delete()
        self.assertContains(self.ed_get("tagline", "ko"), 'name="tagline"')
        response = self.ed_post("tagline", "text", {"tagline": "새 문구"}, lang="ko")
        self.assertEqual(response["X-Editor-Saved"], "1")
        self.assertEqual(SiteText.objects.get(language="ko").tagline, "새 문구")

    def test_quiz_content_in_every_language(self):
        for code, _ in settings.SITE_LANGUAGES:
            questions = QuizQuestion.objects.filter(language=code)
            self.assertEqual(questions.count(), 7, code)
            for q in questions:
                self.assertTrue(all(text for _, text in q.options()), q)
            beans = list(QuizResult.objects.filter(language=code).values_list("bean", flat=True))
            self.assertEqual(beans, ["regular", "dark", "excelsa"], code)

    def test_one_quiz_result_per_coffee_in_each_language(self):
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError), transaction.atomic():
            QuizResult.objects.create(language="id", bean="dark", name="Kedua", coffee="Kopi Hitam", description="x")
        self.assertEqual(QuizResult.objects.filter(bean="dark").count(), len(settings.SITE_LANGUAGES))

    def test_quiz_whatsapp_message_is_one_english_text_in_contact_details(self):
        self.assertNotIn("quiz_whatsapp_message", [f.name for f in SiteText._meta.fields])
        self.assertContains(self.ed_get("contact"), 'name="quiz_whatsapp_message"')
        self.assertEqual(QuizResult.objects.get(language="en", bean="dark").coffee, "Dark Coffee")

    def test_activities_text_in_every_language(self):
        html = self.ed_get("activities").content.decode()
        for field in ("activities_title", "activities_intro", "activities_note",
                      "activities_read_more", "activities_close"):
            self.assertIn(f'name="{field}"', html)
            self.assertEqual(len(set(SiteText.objects.values_list(field, flat=True))), len(settings.SITE_LANGUAGES))

    def test_owner_can_add_an_activity(self):
        response = self.ed_post("activities", "new:activities", {
            "title": "Panen kopi", "price": "IDR 200K untuk 20 menit", "description": "Petik kopi sendiri.",
            "is_active": "on"}, lang="id")
        self.assertEqual(response["X-Editor-Saved"], "1")
        activity = Activity.objects.get(title="Panen kopi")
        self.assertEqual((activity.language, activity.price), ("id", "IDR 200K untuk 20 menit"))

    def test_quiz_result_only_accepts_mp4(self):
        result = QuizResult.objects.get(language="en", bean="dark")
        data = {"bean": "dark", "name": "Noir", "coffee": "Dark Coffee", "description": "Bold."}
        gif = ContentFile(b"GIF89a", name="noir.gif")
        response = self.save_item("quiz-results", result, {**data, "video": gif})
        self.assertEqual(response["X-Editor-Saved"], "0")
        self.assertContains(response, "File extension “gif” is not allowed. Allowed extensions are: mp4.")
        self.assertNotContains(response, 'name="cta_whatsapp"')

    def test_adding_a_second_result_for_a_coffee_shows_a_message(self):
        data = {"bean": "dark", "name": "Kedua", "coffee": "Kopi Hitam", "description": "Pekat."}
        response = self.ed_post("quiz", "new:quiz-results", data, lang="id")
        self.assertEqual(response["X-Editor-Saved"], "0")
        self.assertContains(response, "Dark already has a quiz result in ID. Change that one instead.")
        self.assertEqual(QuizResult.objects.filter(language="id", bean="dark").count(), 1)

    def test_switching_a_result_to_a_coffee_already_used_shows_a_message(self):
        result = QuizResult.objects.get(language="id", bean="regular")
        data = {"bean": "excelsa", "name": result.name, "coffee": result.coffee, "description": result.description}
        response = self.save_item("quiz-results", result, data)
        self.assertEqual(response["X-Editor-Saved"], "0")
        self.assertContains(response, "Excelsa already has a quiz result in ID.")
        result.refresh_from_db()
        self.assertEqual(result.bean, "regular")

    def test_saving_a_quiz_result_keeps_its_own_coffee(self):
        result = QuizResult.objects.get(language="id", bean="dark")
        data = {"bean": "dark", "name": "Noir Baru", "coffee": result.coffee, "description": result.description}
        response = self.save_item("quiz-results", result, data)
        self.assertEqual(response["X-Editor-Saved"], "1")
        result.refresh_from_db()
        self.assertEqual(result.name, "Noir Baru")

    def test_add_result_is_hidden_once_every_coffee_has_one(self):
        response = self.ed_get("quiz", "id")
        self.assertNotContains(response, 'data-block="new:quiz-results"')
        self.assertContains(response, "Every coffee has its result in this language.")
        self.assertContains(response, 'data-block="new:quiz-questions"')

    def test_add_result_comes_back_after_a_result_is_deleted(self):
        result = QuizResult.objects.get(language="id", bean="excelsa")
        self.ed_post("quiz", f"item:quiz-results:{result.pk}", {"action": "delete"}, lang="id")
        response = self.ed_get("quiz", "id")
        self.assertContains(response, 'data-block="new:quiz-results"')
        self.assertNotContains(response, "Every coffee has its result in this language.")
        data = {"bean": "excelsa", "name": "Flora", "coffee": "Kopi Excelsa", "description": "Harum."}
        self.assertEqual(self.ed_post("quiz", "new:quiz-results", data, lang="id")["X-Editor-Saved"], "1")
        self.assertNotContains(self.ed_get("quiz", "id"), 'data-block="new:quiz-results"')

    def test_owner_can_edit_contact_details(self):
        response = self.ed_post("contact", "contact", {
            "whatsapp_number": "+62 812-3456-7890",
            "whatsapp_display": "+62 812-3456-7890",
            "email": "owner@example.com",
            "instagram_handle": "kopisangit",
            "location_name": "Kopi Sangit Farm",
            "location_address": "Bintan, Indonesia",
        })
        self.assertEqual(response["X-Editor-Saved"], "1")
        details = ContactDetails.objects.get(pk=1)
        self.assertEqual(details.email, "owner@example.com")
        self.assertEqual(
            details.google_maps_url,
            "https://www.google.com/maps/search/?api=1&query=Kopi+Sangit+Farm%2C+Bintan%2C+Indonesia",
        )

    def test_add_move_delete(self):
        self.ed_post("about", "new:about-features", {"icon": "*", "title": "Fifth", "description": "x"})
        new = AboutFeature.objects.get(title="Fifth")
        self.assertEqual(new.order, 5)
        self.ed_post("about", f"item:about-features:{new.pk}", {"action": "up"})
        new.refresh_from_db()
        self.assertEqual(new.order, 4)
        first = JourneyStep.objects.get(language="en", order=1)
        self.ed_post("journey", f"item:journey:{first.pk}", {"action": "delete"})
        self.assertEqual(list(JourneyStep.objects.filter(language="en").values_list("order", flat=True)), [1, 2, 3])

    def test_edit_product_price(self):
        product = Product.objects.get(language="en", order=1)
        data = form_values(product, LIST["products"]["fields"])
        data.update(price=150000, pack_grams=120)
        self.save_item("products", product, data)
        product.refresh_from_db()
        self.assertEqual((product.price, product.pack_grams), (150000, 120))

    def test_product_form_has_photo_video_and_language(self):
        product = Product.objects.get(language="en", bean="regular")
        page = self.ed_get("products")
        self.assertContains(page, 'name="image-clear"')
        self.assertContains(page, 'accept=".mp4"')
        self.assertContains(page, "Editing: EN")
        self.assertContains(page, f'data-block="item:products:{product.pk}"')
        self.assertNotContains(page, "Currently:")
        contact = self.ed_get("contact").content.decode()
        self.assertNotIn('type="file"', contact[contact.index('data-block="contact"'):])
        hero = self.ed_get("hero")
        self.assertContains(hero, 'name="image"')
        self.assertNotContains(hero, "Currently:")

    def test_upload_and_remove_persona_video(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        media = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, media)
        product = Product.objects.get(language="en", bean="dark")
        data = form_values(product, LIST["products"]["fields"])

        def block():
            html = self.ed_get("products").content.decode()
            start = html.index(f'data-block="item:products:{product.pk}"')
            return html[start:html.index("</details>", start)]

        with override_settings(MEDIA_ROOT=media):
            video = SimpleUploadedFile("noir.mp4", b"\x00\x00\x00\x18ftypmp42", content_type="video/mp4")
            self.save_item("products", product, {**data, "persona_video": video})
            product.refresh_from_db()
            self.assertEqual(product.persona_video.name, "products/personas/noir.mp4")
            self.assertIn('name="persona_video-clear"', block())
            self.assertIn('<video class="photo__thumb"', block())
            self.assertContains(self.client.get("/products/"), "media/products/personas/noir.mp4")
            self.save_item("products", product, {**data, "persona_video-clear": "on"})
            product.refresh_from_db()
            self.assertFalse(product.persona_video)
            self.assertNotIn('name="persona_video-clear"', block())
            self.assertNotContains(self.client.get("/products/"), "products__persona")
            wrong = SimpleUploadedFile("noir.gif", b"GIF89a", content_type="image/gif")
            self.assertContains(self.save_item("products", product, {**data, "persona_video": wrong}), "field__error")

    def post_price(self, price):
        product = Product.objects.get(language="en", order=1)
        data = form_values(product, LIST["products"]["fields"])
        data.update(price=price, pack_grams=120)
        response = self.save_item("products", product, data)
        product.refresh_from_db()
        return response, product

    def test_price_accepts_indonesian_and_english_writing(self):
        for typed in ("150.000", "150,000", "Rp 150.000", "Rp150.000", "rp. 150.000", "150000", " 150.000 "):
            with self.subTest(typed=typed):
                Product.objects.filter(language="en", order=1).update(price=1)
                response, product = self.post_price(typed)
                self.assertEqual(response["X-Editor-Saved"], "1")
                self.assertEqual(product.price, 150000)
        response, product = self.post_price("1.250.000")
        self.assertEqual(product.price, 1250000)
        response, product = self.post_price("")
        self.assertIsNone(product.price)

    def test_price_refuses_decimals_and_odd_grouping(self):
        for typed in ("150.5", "15.00.0", "1,5", "150.000,00", "1.500,000", "abc", "-150.000", "150 000"):
            with self.subTest(typed=typed):
                response, product = self.post_price(typed)
                self.assertEqual(response["X-Editor-Saved"], "0")
                self.assertContains(response, "Type the full price, e.g. 150.000")
                self.assertEqual(product.price, 150000)

    def test_dashboard_shows_beans_and_powder_price(self):
        Product.objects.filter(language="en", order=1).update(powder_price=95000)
        page = self.ed_get("products")
        self.assertContains(page, "Beans price")
        self.assertContains(page, "Powder price")
        self.assertContains(page, "Leave empty if this coffee isn&#x27;t sold as powder.")
        self.assertContains(page, 'value="95.000"')
        product = Product.objects.get(language="en", order=1)
        data = form_values(product, LIST["products"]["fields"])
        data.update(price="Rp 160.000", powder_price="")
        self.save_item("products", product, data)
        product.refresh_from_db()
        self.assertEqual((product.price, product.powder_price), (160000, None))
        data.update(powder_price="9,5")
        response = self.save_item("products", product, data)
        self.assertEqual(response["X-Editor-Saved"], "0")
        self.assertContains(response, "Type the full price, e.g. 150.000")

    def test_price_shows_rupiah_with_dots(self):
        page = self.ed_get("products")
        self.assertContains(page, 'value="150.000"')
        self.assertContains(page, 'value="180.000"')
        self.assertNotContains(page, 'value="150000"')

    def test_price_round_trip_resubmits_unchanged(self):
        page = self.ed_get("products")
        self.assertContains(page, 'type="text" name="price"')
        shown = re.search(r'type="text" name="price" value="([^"]+)"', page.content.decode()).group(1)
        self.assertEqual(shown, "150.000")
        response, product = self.post_price(shown)
        self.assertEqual(response["X-Editor-Saved"], "1")
        self.assertEqual(product.price, 150000)

    def test_unknown_language_and_section(self):
        self.assertEqual(self.client.get("/dashboard/edit/hero/?lang=xx").status_code, 404)
        self.assertEqual(self.client.get("/dashboard/list/nope/").status_code, 404)
        self.assertEqual(self.ed_get("hero", "xx").status_code, 404)
        self.assertEqual(self.ed_get("nope").status_code, 404)


@override_settings(PUBLIC_PAGES_REDIRECT=False)
class PublicSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)

    def test_pages(self):
        en = self.client.get("/")
        self.assertContains(en, "From Farm to Cup")
        self.assertNotContains(en, "export-card")
        self.assertNotContains(en, 'id="ekspor"')
        self.assertNotContains(en, "Bulk orders are available.")
        self.assertNotContains(en, "Premium coffee powder from our selected beans")
        self.assertNotContains(en, "Sangit Coffee Powder")
        self.assertNotContains(en, 'id="produk"')
        shop = self.client.get("/products/")
        self.assertContains(shop, "Premium coffee powder from our selected beans")
        self.assertContains(shop, "Buy our coffee at the plantation or order online.")
        self.assertContains(shop, "Bulk orders are available.")
        self.assertContains(en, 'href="static/css/site.css?v=')
        idn = self.client.get("/id/")
        self.assertContains(idn, "Dari Kebun ke Cangkir")
        self.assertContains(idn, 'href="../static/css/site.css?v=')
        self.assertEqual(self.client.get("/xx/").status_code, 404)

    def test_quiz_title_in_every_language(self):
        for code, _ in settings.SITE_LANGUAGES:
            prefix = "" if code == settings.SITE_LANGUAGES[0][0] else f"/{code}"
            response = self.client.get(f"{prefix}/")
            text = SiteText.objects.get(language=code)
            self.assertContains(response, f'<h2 class="heading">{text.quiz_title}</h2>', html=True)

    def test_separate_quiz_page_is_gone(self):
        self.assertEqual(self.client.get("/quiz/").status_code, 404)
        self.assertEqual(self.client.get("/id/quiz/").status_code, 404)

    def test_quiz_is_on_home_page_after_stats_in_every_language(self):
        for prefix in ("", "/id", "/zh", "/ko"):
            html = self.client.get(f"{prefix}/").content.decode()
            self.assertIn('id="kuis"', html)
            self.assertEqual(html.count("data-quiz-question"), 7)
            self.assertLess(html.index('class="stats"'), html.index('id="kuis"'))
            self.assertLess(html.index('id="kuis"'), html.index('id="kontak"'))

    def test_quiz_has_previous_question_button_after_the_first_question(self):
        labels = {"": "Previous question", "/id": "Pertanyaan sebelumnya", "/zh": "上一题", "/ko": "이전 질문"}
        for prefix, label in labels.items():
            html = self.client.get(f"{prefix}/").content.decode()
            self.assertEqual(html.count("data-quiz-back"), 6, prefix)
            self.assertIn(label, html)
            first = html.index("data-quiz-question")
            second = html.index("data-quiz-question", first + 1)
            self.assertNotIn("data-quiz-back", html[first:second])

    def test_quiz_lists_questions_and_results(self):
        response = self.client.get("/")
        html = response.content.decode()
        self.assertEqual(html.count("data-quiz-question"), 7)
        for bean in ("regular", "dark", "excelsa"):
            self.assertEqual(html.count(f'data-bean="{bean}"'), 7)
            self.assertIn(f'data-quiz-result="{bean}"', html)
        self.assertContains(response, 'data-progress="Question {n} of {total}"')
        self.assertContains(response, "Beanie")

    def test_quiz_whatsapp_message_is_english_on_every_page(self):
        message = "?text=Hi%21%20I%20took%20the%20coffee%20personality%20quiz%20and%20I%27d%20like%20to%20buy%20Dark%20Coffee%20beans."
        for url in ("/", "/ko/"):
            dark = next(r for r in self.client.get(url).context["quiz_results"] if r.bean == "dark")
            self.assertEqual(dark.whatsapp_link, "https://wa.me/6287876843686" + message)
        details = ContactDetails.objects.get(pk=1)
        details.quiz_whatsapp_message = ""
        details.save()
        dark = next(r for r in self.client.get("/").context["quiz_results"] if r.bean == "dark")
        self.assertEqual(dark.whatsapp_link, "https://wa.me/6287876843686")

    def test_quiz_video_falls_back_to_english(self):
        QuizResult.objects.filter(language="en", bean="excelsa").update(video="quiz/flora.mp4")
        for url in ("/", "/zh/"):
            self.assertContains(self.client.get(url), 'media/quiz/flora.mp4"')
        QuizResult.objects.filter(language="zh", bean="excelsa").update(video="quiz/flora-zh.mp4")
        self.assertContains(self.client.get("/zh/"), 'media/quiz/flora-zh.mp4"')

    def test_menu_follows_the_page_scroll_order(self):
        for prefix in ("", "/id", "/zh", "/ko"):
            response = self.client.get(f"{prefix}/")
            html = response.content.decode()
            anchors = [href for _, href in response.context["nav"]]
            self.assertEqual(anchors, ["#tentang", "#kebun", "#kuis", "#kontak"])
            positions = [html.index(f'id="{a[1:]}"') for a in anchors]
            self.assertEqual(positions, sorted(positions))

    def test_activities_page_in_every_language(self):
        for code, _ in settings.SITE_LANGUAGES:
            prefix = "" if code == settings.SITE_LANGUAGES[0][0] else f"/{code}"
            response = self.client.get(f"{prefix}/activities/")
            text = SiteText.objects.get(language=code)
            self.assertContains(response, f'<h1 class="heading">{text.activities_title}</h1>', html=True)
            self.assertContains(response, text.activities_note)
        self.assertEqual(self.client.get("/xx/activities/").status_code, 404)

    def test_activities_page_shows_visible_cards_with_cost(self):
        Activity.objects.create(language="id", order=1, title="Panen kopi", price="IDR 300K untuk 15 peluru")
        Activity.objects.create(language="id", order=2, title="Tersembunyi", is_active=False)
        response = self.client.get("/id/activities/")
        self.assertContains(response, "Panen kopi")
        self.assertContains(response, '<p class="activity-card__price">IDR 300K untuk 15 peluru</p>', html=True)
        self.assertNotContains(response, "Tersembunyi")
        main = response.content.decode().split("<main", 1)[1].split("</main>", 1)[0]
        self.assertNotIn("wa.me", main)

    def test_hero_button_opens_activities_page(self):
        for prefix, href, label in (("", "activities/", "View Activities"), ("/id", "../id/activities/", "Lihat Aktivitas")):
            response = self.client.get(f"{prefix}/")
            self.assertContains(response, f'<a href="{href}" class="btn btn--solid">{label}</a>', html=True)

    def test_farm_activities_in_every_language(self):
        for prefix in ("", "/id", "/zh", "/ko"):
            html = self.client.get(f"{prefix}/activities/").content.decode()
            self.assertEqual(html.count('class="activity-card"'), 7)
            self.assertEqual(html.count('class="activity-card__price"'), 12)
        en = self.client.get("/activities/")
        self.assertContains(en, "Coffee Farm Educational Tour")
        self.assertContains(en, "IDR 300K for 15 bullets")

    def test_long_activity_description_is_cut_with_read_more(self):
        Activity.objects.all().delete()
        long_text = " ".join(f"kata{i}" for i in range(1, 31))
        Activity.objects.create(language="id", order=1, title="Panjang", description=long_text)
        Activity.objects.create(language="id", order=2, title="Pendek", description="Cukup pendek.")
        Activity.objects.create(language="zh", order=1, title="长", description="咖" * 60)
        idn = self.client.get("/id/activities/")
        self.assertContains(idn, "kata20…")
        card_text = idn.content.decode().split('class="activity-card__text">', 1)[1].split("</p>", 1)[0]
        self.assertNotIn("kata21", card_text)
        self.assertContains(idn, "Baca selengkapnya…", count=1)
        self.assertContains(idn, "Cukup pendek.")
        zh = self.client.get("/zh/activities/")
        self.assertContains(zh, "咖" * 40 + "…")
        self.assertContains(zh, "阅读更多…")

    def test_each_activity_opens_a_popup_with_the_full_text(self):
        long_text = " ".join(f"kata{i}" for i in range(1, 31))
        activity = Activity.objects.create(language="id", order=1, title="Panjang", description=long_text)
        response = self.client.get("/id/activities/")
        self.assertContains(response, f'data-activity-open="activity-{activity.pk}"')
        self.assertContains(response, f'<dialog class="activity-dialog" id="activity-{activity.pk}"')
        self.assertContains(response, long_text)
        self.assertContains(response, 'aria-label="Tutup"')
        self.assertNotContains(response, "<form")

    def test_activities_page_links_back_to_home(self):
        en = self.client.get("/activities/")
        self.assertContains(en, 'href="../#tentang"')
        self.assertContains(en, 'href="../id/activities/"')
        self.assertContains(en, 'href="../static/css/site.css?v=')
        idn = self.client.get("/id/activities/")
        self.assertContains(idn, 'href="../../id/#kebun"')
        self.assertContains(idn, 'href="../../activities/"')
        home = self.client.get("/")
        self.assertContains(home, 'href="#tentang"')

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
                self.assertContains(page, regular, count=4)
                self.assertContains(page, excelsa, count=2)
                self.assertNotContains(page, "kg")

    def test_no_price_shows_nothing(self):
        Product.objects.update(price=None, powder_price=None)
        self.assertNotContains(self.client.get("/products/"), "product-card__prices")

    def price_rows(self, url, name):
        page = self.client.get(url).content.decode()
        card = page[page.index(f">{name}</h3>"):]
        card = card[:card.index("</article>")]
        return re.findall(r"<dt>(.*?)</dt>\s*<dd><span class=\"product-card__price-value\">(.*?)</span>", card)

    def test_beans_and_powder_prices_show_in_their_own_rows(self):
        Product.objects.filter(name="Kopi Sangit Dark").update(price=150000, powder_price=95000)
        self.assertEqual(self.price_rows("/products/", "Kopi Sangit Dark"),
                         [("Beans", "Rp150,000"), ("Powder", "Rp95,000")])
        Product.objects.filter(language="id", order=2).update(price=150000, powder_price=95000)
        self.assertEqual(self.price_rows("/id/products/", Product.objects.get(language="id", order=2).name),
                         [("Biji", "Rp150.000"), ("Bubuk", "Rp95.000")])

    def test_empty_powder_price_hides_the_powder_row(self):
        Product.objects.filter(name="Kopi Sangit Dark").update(powder_price=None)
        self.assertEqual(self.price_rows("/products/", "Kopi Sangit Dark"), [("Beans", "Rp150,000")])
        Product.objects.filter(name="Kopi Sangit Dark").update(price=None, powder_price=90000)
        self.assertEqual(self.price_rows("/products/", "Kopi Sangit Dark"), [("Powder", "Rp90,000")])

    def test_migration_copies_beans_price_to_powder(self):
        from importlib import import_module

        from django.apps import apps
        migration = import_module("site_content.migrations.0018_product_powder_price")
        Product.objects.filter(language="en", order=1).update(powder_price=None, price=123000)
        Product.objects.filter(language="en", order=2).update(powder_price=None, price=None)
        Product.objects.filter(language="en", order=3).update(powder_price=99000)
        migration.copy_price_to_powder(apps, None)
        self.assertEqual(list(Product.objects.filter(language="en").order_by("order").values_list("powder_price", flat=True)),
                         [123000, None, 99000])

    def test_header_buttons_link_to_products_and_activities(self):
        pages = {
            "/": ("products/", "View Products", "activities/", "View Activities"),
            "/id/": ("../id/products/", "Lihat Produk", "../id/activities/", "Lihat Aktivitas"),
            "/zh/": ("../zh/products/", "查看产品", "../zh/activities/", "查看活动"),
            "/ko/": ("../ko/products/", "제품 보기", "../ko/activities/", "체험 활동 보기"),
            "/products/": ("../products/", "View Products", "../activities/", "View Activities"),
            "/id/activities/": ("../../id/products/", "Lihat Produk", "../../id/activities/", "Lihat Aktivitas"),
        }
        for url, (products, products_label, activities, activities_label) in pages.items():
            with self.subTest(url=url):
                page = self.client.get(url)
                header = page.content.decode().split('<div class="navbar__links')[0]
                self.assertInHTML(f'<a href="{products}" class="navbar__button{" is-active" if "products/" in url else ""}">{products_label}</a>', header)
                self.assertInHTML(f'<a href="{activities}" class="navbar__button{" is-active" if "activities/" in url else ""}">{activities_label}</a>', header)
                self.assertNotIn("#produk", page.content.decode())
        for url in ("/", "/id/", "/zh/", "/ko/"):
            self.assertNotContains(self.client.get(url), "product-card")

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
                self.assertContains(page, f'href="{css}')
                self.assertContains(page, f'href="{about}"')
                self.assertContains(page, f'href="{other_lang}"')
        self.assertEqual(self.client.get("/xx/products/").status_code, 404)

    def test_persona_video_follows_the_product_not_its_position(self):
        for bean in ("regular", "dark", "excelsa"):
            Product.objects.filter(language="en", bean=bean).update(persona_video=f"products/personas/{bean}.mp4")
        Product.objects.filter(language="en", bean="regular").update(order=3)
        Product.objects.filter(language="en", bean="excelsa").update(order=1)
        Product.objects.filter(language="id", bean="dark").update(persona_video="products/personas/hitam.mp4")
        Product.objects.create(language="en", order=4, name="Kopi Sangit Honey", roast_level="Light",
                               description="New")
        pattern = r'class="products__persona" src="[./]*media/products/personas/(\w+)\.mp4"'
        page = self.client.get("/products/").content.decode()
        self.assertEqual(re.findall(pattern, page), ["excelsa", "dark", "regular"])
        self.assertLess(page.index("Kopi Sangit Excelsa"), page.index("personas/excelsa.mp4"))
        self.assertLess(page.index("personas/excelsa.mp4"), page.index("Kopi Sangit Dark"))
        self.assertEqual(page.count('class="products__persona"'), 3)
        page = self.client.get("/id/products/").content.decode()
        self.assertEqual(re.findall(pattern, page), ["regular", "hitam", "excelsa"])

    def test_no_persona_without_a_video(self):
        self.assertNotContains(self.client.get("/products/"), "products__persona")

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
            self.assertTrue((tmp / "dist" / "activities" / "index.html").exists())
            self.assertTrue((tmp / "dist" / "ko" / "activities" / "index.html").exists())
            self.assertFalse((tmp / "dist" / "quiz").exists())
            self.assertTrue((tmp / "dist" / "404.html").exists())
            self.assertIn("X-Content-Type-Options", (tmp / "dist" / "_headers").read_text())
            self.assertFalse((tmp / "dist" / ".nojekyll").exists())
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


@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False)
class ImageOptimisationTests(EditorClient, TestCase):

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
        resp = self.save_item("products", product, {
            **form_values(product, LIST["products"]["fields"]),
            "image": SimpleUploadedFile("Phone Photo.JPG", self.jpeg(3000, 2000), content_type="image/jpeg"),
        })
        self.assertEqual(resp["X-Editor-Saved"], "1")
        product.refresh_from_db()
        self.assertTrue(product.image.name.startswith("products/"), product.image.name)
        self.assertTrue(product.image.name.endswith(".webp"), product.image.name)
        with Image.open(self.media / product.image.name) as im:
            self.assertEqual((im.format, im.size), ("WEBP", (800, 533)))

    def test_new_photo_is_used_in_every_language(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.admin)
        before = dict(Hero.objects.values_list("language", "description"))
        hero = Hero.objects.get(language="id")
        data = {f: getattr(hero, f) for f in SINGLE["hero"]["fields"] if f != "image"}
        data.update(description="Deskripsi baru",
                    image=SimpleUploadedFile("farm.jpg", self.jpeg(400, 300), content_type="image/jpeg"))
        self.ed_post("hero", "single:hero", data, lang="id")
        hero.refresh_from_db()
        self.assertTrue(hero.image.name.startswith("hero/farm"), hero.image.name)
        self.assertEqual(set(Hero.objects.values_list("image", flat=True)), {hero.image.name})
        before["id"] = "Deskripsi baru"
        self.assertEqual(dict(Hero.objects.values_list("language", "description")), before)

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
        Hero.objects.update(image="hero/old.jpg")
        call_command("optimize_images", "--delete-originals", stdout=open(os.devnull, "w"))
        self.assertEqual(set(Hero.objects.values_list("image", flat=True)), {"hero/old.webp"})
        self.assertFalse((self.media / "hero" / "old.jpg").exists())
        with Image.open(self.media / "hero" / "old.webp") as im:
            self.assertEqual(im.size[0], 1920)
        call_command("optimize_images", stdout=open(os.devnull, "w"))
        self.assertEqual(set(Hero.objects.values_list("image", flat=True)), {"hero/old.webp"})

    def test_public_page_lazy_loads_below_the_fold(self):
        html = self.client.get("/").content.decode()
        self.assertIn('fetchpriority="high"', html)
        self.assertIn('hero/hero.webp', html)
        self.assertNotIn('.jpg"', html.split("<body", 1)[1])
        products = self.client.get("/products/").content.decode()
        for page, marker in ((html, 'class="contact-card__icon"'), (html, 'class="contact-section__bg"'), (products, 'alt="Kopi Sangit Dark"')):
            tag = page[page.rindex("<img", 0, page.index(marker)):]
            self.assertIn('loading="lazy"', tag[:tag.index(">")], marker)

    def test_tall_photo_height_is_capped(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        step = JourneyStep.objects.get(language="en", order=1)
        step.image = SimpleUploadedFile("tall.jpg", self.jpeg(1000, 4000))
        step.save()
        with Image.open(self.media / step.image.name) as im:
            self.assertEqual(im.size, (300, 1200))

    def test_large_phone_photo_keeps_full_target_size(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        hero = Hero.objects.get(language="en")
        hero.image = SimpleUploadedFile("big.jpg", self.jpeg(6000, 4000))
        hero.save()
        with Image.open(self.media / hero.image.name) as im:
            self.assertEqual(im.size, (1920, 1280))

    def test_giant_png_is_refused_before_processing(self):
        from io import BytesIO

        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        buf = BytesIO()
        Image.new("1", (8000, 8000)).save(buf, "PNG")
        self.client.force_login(self.admin)
        product = Product.objects.get(language="en", name="Kopi Sangit Dark")
        old = product.image.name
        with mock.patch("site_content.models.to_webp") as to_webp:
            resp = self.save_item("products", product, {
                **form_values(product, LIST["products"]["fields"]),
                "image": SimpleUploadedFile("huge.png", buf.getvalue(), content_type="image/png"),
            })
        to_webp.assert_not_called()
        self.assertContains(resp, "This photo is 8,000 × 8,000 pixels, too large to process.")
        self.assertContains(resp, "under 50 megapixels")
        product.refresh_from_db()
        self.assertEqual(product.image.name, old)

    def test_pixel_check_allows_normal_photos(self):
        from io import BytesIO

        from PIL import Image

        from site_content.images import too_many_pixels
        buf = BytesIO()
        Image.new("RGB", (4000, 3000)).save(buf, "PNG")
        self.assertIsNone(too_many_pixels(buf))
        self.assertEqual(buf.tell(), 0)
        self.assertIsNone(too_many_pixels(BytesIO(b"not an image")))

    def test_upload_over_limit_is_refused(self):
        from unittest import mock

        from django.core.files.uploadedfile import SimpleUploadedFile
        self.client.force_login(self.admin)
        product = Product.objects.get(language="en", name="Kopi Sangit Dark")
        old = product.image.name
        patcher = mock.patch("site_content.models.MAX_UPLOAD_MB", 0)
        patcher.start()
        self.addCleanup(patcher.stop)
        resp = self.save_item("products", product, {
            **form_values(product, LIST["products"]["fields"]),
            "image": SimpleUploadedFile("huge.jpg", self.jpeg(400, 300), content_type="image/jpeg"),
        })
        self.assertEqual(resp["X-Editor-Saved"], "0")
        self.assertContains(resp, "Please upload a file under 0 MB.")
        product.refresh_from_db()
        self.assertEqual(product.image.name, old)


@override_settings(PUBLIC_PAGES_REDIRECT=False)
class ContactSectionTests(TestCase):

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
        self.assertIn('media/journey/quote.webp', section)
        self.assertIn(f"© {date.today().year} Kopi Sangit", section)
        self.assertIn('href="#kebun"', section)
        self.assertIn("https://wa.me/", section)

    def test_four_cards_with_review_last(self):
        section = self.contact_html()
        keys = [k for k in ("whatsapp", "email", "instagram", "review") if f"contact-card--{k}" in section]
        self.assertEqual(keys, ["whatsapp", "email", "instagram", "review"])
        order = [section.index(f"contact-card--{k}") for k in keys]
        self.assertEqual(order, sorted(order))
        self.assertIn("writereview?placeid=ChIJ0c8lXyx52TERapXhX5FwYcw", section)

    def test_map_pins_the_farm_in_the_page_language(self):
        en, idn = self.contact_html("/"), self.contact_html("/id/")
        self.assertIn('src="https://maps.google.com/maps?cid=14727176026159420778&amp;output=embed&amp;hl=en"', en)
        self.assertIn("cid=14727176026159420778&amp;output=embed&amp;hl=id", idn)
        self.assertNotIn("map__address", en)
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
        page = self.client.get("/dashboard/editor/contact/?lang=id", **AJAX)
        self.assertContains(page, 'name="google_review_url"')
        for field in ("contact_image", "opening_hours", "review_title", "hours_title"):
            self.assertContains(page, f'name="{field}"')


NAMES = ["coffee-bushes", "manual-roasting", "machine-roasting", "stingless-bees"]


@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False)
class JourneyCardTests(EditorClient, TestCase):

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.admin)
        self.step = JourneyStep.objects.get(language="id", order=2)

    def add_card(self, title, card_type="fact", text="Teks kartu."):
        return self.ed_post("journey", f"new:journey-cards:{self.step.pk}",
                            {"card_type": card_type, "title": title, "text": text}, lang="id")

    def test_add_cards_to_one_stage(self):
        resp = self.add_card("Biji jantan")
        self.assertEqual(resp["X-Editor-Saved"], "1")
        self.assertEqual(resp["X-Editor-Block"], f"list:journey-cards:{self.step.pk}")
        self.add_card("Musim panen", card_type="how")
        cards = list(JourneyCard.objects.filter(step=self.step))
        self.assertEqual([(c.title, c.order, c.language) for c in cards],
                         [("Biji jantan", 1, "id"), ("Musim panen", 2, "id")])
        page = self.ed_get("journey", "id")
        self.assertContains(page, "Biji jantan")
        self.assertContains(page, "Fun fact")
        self.assertContains(page, 'Cards of stage 02 <span class="ed-count">2</span>')

    def test_order_is_per_stage(self):
        other = JourneyStep.objects.get(language="id", order=3)
        JourneyCard.objects.create(step=other, title="Di tahap lain", text="x", order=1)
        self.add_card("Pertama")
        self.add_card("Kedua")
        second = JourneyCard.objects.get(title="Kedua")
        self.ed_post("journey", f"item:journey-cards:{second.pk}", {"action": "up"}, lang="id")
        self.assertEqual(list(JourneyCard.objects.filter(step=self.step).values_list("title", flat=True)),
                         ["Kedua", "Pertama"])
        self.ed_post("journey", f"item:journey-cards:{second.pk}", {"action": "delete"}, lang="id")
        self.assertEqual(list(JourneyCard.objects.filter(step=self.step).values_list("title", "order")),
                         [("Pertama", 1)])
        self.assertEqual(JourneyCard.objects.get(title="Di tahap lain").order, 1)

    def test_card_needs_a_stage_in_the_same_language(self):
        self.assertEqual(self.ed_post("journey", "new:journey-cards", {"title": "x"}, lang="id").status_code, 404)
        self.assertEqual(self.ed_post("journey", f"new:journey-cards:{self.step.pk}", {"title": "x"},
                                      lang="en").status_code, 404)

    def test_public_page_shows_stage_panels(self):
        self.add_card("Biji jantan", text="Satu biji bulat.")
        html = self.client.get("/id/").content.decode()
        for n, name in enumerate(NAMES, start=1):
            self.assertIn(f'id="{name}" data-legacy="{n}"', html)
            self.assertIn(f'aria-controls="{name}"', html)
        self.assertNotIn('id="step-02"', html)
        self.assertNotRegex(html, r'id="stage-\d')
        self.assertIn("1 kartu", html)
        self.assertIn("Tahap 2 / 4", html)
        panel = html[html.index(f'id="{NAMES[1]}"'):html.index(f'id="{NAMES[2]}"')]
        self.assertIn("Tentang tahap ini", panel)
        self.assertIn("Fakta menarik", panel)
        self.assertIn("Satu biji bulat.", panel)
        self.assertIn(f'href="#{NAMES[0]}"', panel)
        self.assertIn(f'href="#{NAMES[2]}"', panel)
        en = self.client.get("/").content.decode()
        self.assertNotIn("Biji jantan", en)
        self.assertNotIn("cards &rsaquo;", en)

    def test_cards_are_exported_and_deleted_with_their_stage(self):
        self.add_card("Biji jantan")
        from dashboard.sections import ALL_MODELS
        from site_content.management.commands.export_content import MODELS
        self.assertIn(JourneyCard, ALL_MODELS)
        self.assertIn("site_content.JourneyCard", MODELS)
        self.step.delete()
        self.assertFalse(JourneyCard.objects.exists())


@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False)
class JourneyLinkNameTests(EditorClient, TestCase):

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.admin)

    def panels(self, url="/"):
        html = self.client.get(url).content.decode()
        return re.findall(r'<div class="stage-panel" id="([^"]+)"(?: data-legacy="(\d+)")?[^>]*>.*?'
                          r'class="stage-panel__title"[^>]*>([^<]+)<', html, re.S)

    def step(self, language, order):
        return JourneyStep.objects.get(language=language, order=order)

    def edit(self, step, **changes):
        data = {"title": step.title, "slug": step.slug, "description": step.description}
        data.update(changes)
        return self.save_item("journey", step, data)

    def test_every_language_uses_the_same_names(self):
        for code, _ in settings.SITE_LANGUAGES:
            self.assertEqual(list(JourneyStep.objects.filter(language=code).values_list("slug", flat=True)), NAMES)

    def test_reorder_keeps_each_link_on_its_stage(self):
        before = {name: title for name, _legacy, title in self.panels()}
        last = self.step("en", 4)
        for _ in range(3):
            self.ed_post("journey", f"item:journey:{last.pk}", {"action": "up"})
        self.assertEqual(self.step("en", 1).pk, last.pk)
        after = self.panels()
        self.assertEqual([name for name, _l, _t in after][0], "stingless-bees")
        self.assertEqual({name: title for name, _legacy, title in after}, before)
        self.assertEqual({name: legacy for name, legacy, _t in after},
                         {name: str(n) for n, name in enumerate(NAMES, start=1)})

    def test_deleted_stage_number_no_longer_resolves(self):
        self.ed_post("journey", f"item:journey:{self.step('en', 2).pk}", {"action": "delete"})
        legacy = {legacy for _name, legacy, _t in self.panels()}
        self.assertEqual(legacy, {"1", "3", "4"})
        self.assertEqual([n for n, _l, _t in self.panels("/id/")], NAMES)

    def test_site_js_resolves_names_old_numbers_and_unknown_links(self):
        js = (Path(settings.BASE_DIR) / "static" / "js" / "site.js").read_text()
        self.assertIn("data-legacy", js)
        self.assertIn("(?:stage|step)-(\\d+)", js)
        self.assertIn("root.scrollIntoView", js)

    def test_new_stage_without_name_is_named_from_title(self):
        self.ed_post("journey", "new:journey", {"title": "Drying the Beans!", "slug": "", "description": "x"})
        self.assertEqual(JourneyStep.objects.get(title="Drying the Beans!").slug, "drying-the-beans")
        self.ed_post("journey", "new:journey", {"title": "Drying the beans", "slug": "", "description": "x"})
        self.assertEqual(JourneyStep.objects.get(title="Drying the beans").slug, "drying-the-beans-2")
        self.ed_post("journey", "new:journey", {"title": "晒豆", "slug": "", "description": "x"}, lang="zh")
        self.assertEqual(JourneyStep.objects.get(title="晒豆").slug, "drying-the-beans")
        self.assertIsNone(JourneyStep.objects.get(title="晒豆").legacy_number)

    def test_name_is_tidied(self):
        self.edit(self.step("en", 1), slug="  Coffee Trees ")
        self.assertEqual(self.step("en", 1).slug, "coffee-trees")

    def test_duplicate_name_in_same_language_refused(self):
        page = self.edit(self.step("en", 1), slug="manual-roasting")
        self.assertContains(page, "Another stage in this language already uses this link name.")
        self.assertEqual(self.step("en", 1).slug, "coffee-bushes")

    def test_invalid_and_reserved_names_refused(self):
        cases = {
            "coffee/bushes": "Use only small letters (a-z), numbers and dashes",
            "kopi_sangit": "Use only small letters (a-z), numbers and dashes",
            "-coffee": "Use only small letters (a-z), numbers and dashes",
            "stage-2": "kept for the old QR codes",
            "step-01": "kept for the old QR codes",
            "kontak": "already used by another part of the page",
        }
        for name, message in cases.items():
            with self.subTest(name=name):
                self.assertContains(self.edit(self.step("en", 1), slug=name), message)
                self.assertEqual(self.step("en", 1).slug, "coffee-bushes")

    @override_settings(SITE_URL="https://kopisangit.pages.dev/")
    def test_rename_warns_with_the_new_link(self):
        step = self.step("id", 1)
        page = self.edit(step, slug="pohon-kopi")
        self.assertContains(page, "You changed the link name.")
        self.assertContains(page, "you&#x27;ll need a new QR code")
        self.assertContains(page, "New link: https://kopisangit.pages.dev/id/?ref=qr-pohon-kopi#pohon-kopi")
        self.assertContains(self.ed_get("journey", "id"), "Step 01 has a different link name in other languages")
        same = self.edit(self.step("id", 2), title="Sangrai Manual")
        self.assertNotContains(same, "You changed the link name.")

    def test_edit_form_always_shows_the_warning(self):
        html = self.ed_get("journey").content.decode()
        self.assertIn("Link name", html)
        warning = "QR codes already printed for this stage will stop opening it"
        self.assertEqual(html.count(warning), JourneyStep.objects.filter(language="en").count() + 1)
        new = html[html.index('data-block="new:journey"'):]
        self.assertIn("you&#x27;ll need a new QR code", new)

    @override_settings(SITE_URL="https://kopisangit.pages.dev/")
    def test_qr_links_listed_on_dashboard(self):
        en = self.ed_get("journey", "en")
        self.assertContains(en, 'value="https://kopisangit.pages.dev/?ref=qr-coffee-bushes#coffee-bushes"')
        self.assertNotContains(en, "#stage-1")
        self.assertNotContains(en, "different link name")
        ko = self.ed_get("journey", "ko")
        self.assertContains(ko, 'value="https://kopisangit.pages.dev/ko/?ref=qr-stingless-bees#stingless-bees"')

    def test_static_build_uses_names(self):
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        JourneyStep.objects.filter(language="zh", order=1).update(order=9)
        call_command("build_static", out=str(out), stdout=StringIO())
        for page in ("index.html", "id/index.html", "zh/index.html", "ko/index.html"):
            html = (out / page).read_text(encoding="utf-8")
            for n, name in enumerate(NAMES, start=1):
                self.assertIn(f'id="{name}" data-legacy="{n}"', html)
        zh = (out / "zh" / "index.html").read_text(encoding="utf-8")
        self.assertLess(zh.index('id="manual-roasting"'), zh.index('id="coffee-bushes"'))

@override_settings(AUTO_PUBLISH=False)
class OwnerScreensTests(EditorClient, TestCase):

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.editor = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.editor)
        self.media = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.media)
        override = override_settings(MEDIA_ROOT=self.media)
        override.enable()
        self.addCleanup(override.disable)

    @staticmethod
    def resubmit(form, **extra):
        data = {}
        for field in form:
            kind = field.field.widget.input_type if hasattr(field.field.widget, "input_type") else ""
            value = field.field.prepare_value(field.value())
            if kind == "file" or value is None:
                continue
            if kind == "checkbox":
                if value:
                    data[field.html_name] = "on"
            else:
                data[field.html_name] = value
        data.update(extra)
        return data

    @staticmethod
    def form_nodes(nodes):
        for node in nodes:
            if node["kind"] == "form":
                yield node
            elif node["kind"] == "list":
                yield from list(OwnerScreensTests.form_nodes(node["items"]))[:2]
            elif node["kind"] == "item":
                yield node
                if node["children"]:
                    yield from OwnerScreensTests.form_nodes([node["children"]])

    def node(self, part, key, lang="en"):
        from .editor import _find
        return _find(self.ed_get(part, lang).context["nodes"], key)

    def save_node(self, part, key, lang="en", **extra):
        return self.ed_post(part, key, self.resubmit(self.node(part, key, lang)["form"], **extra), lang=lang)

    def test_every_section_saves_unchanged(self):
        JourneyCard.objects.create(step=JourneyStep.objects.get(language="id", order=1), language="id",
                                   title="Kartu", text="x", order=1)
        for part in PARTS:
            for code, _ in settings.SITE_LANGUAGES:
                for node in self.form_nodes(self.ed_get(part, code).context["nodes"]):
                    with self.subTest(part=part, lang=code, block=node["key"]):
                        response = self.ed_post(part, node["key"], self.resubmit(node["form"]), lang=code)
                        self.assertEqual(response["X-Editor-Saved"], "1", response.content.decode()[:500])

    def product_block(self, product, key=None):
        html = self.ed_get("products").content.decode()
        start = html.index(f'data-block="{key or f"item:products:{product.pk}"}"')
        return html[start:html.index("</details>", start)]

    def test_photo_field_shows_preview_replace_and_remove(self):
        product = Product.objects.get(language="en", order=1)
        block = self.product_block(product)
        self.assertIn(f'class="photo__thumb" src="/media/{product.image.name}"', block)
        self.assertIn("Replace photo", block)
        self.assertIn('name="image-clear"', block)
        self.assertIn("Remove photo", block)
        self.assertNotIn("Currently:", block)
        self.assertNotIn("Change:", block)
        self.assertIn(f'<label class="field__check" for="ed-item-products-{product.pk}-is_active">', block)
        empty = self.product_block(product, "new:products")
        self.assertIn("Add photo", empty)
        self.assertIn("No photo", empty)
        self.assertNotIn("Remove photo", empty)

    def test_photo_can_be_replaced_and_removed(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        product = Product.objects.get(language="en", order=1)
        key = f"item:products:{product.pk}"
        photo = SimpleUploadedFile("new.jpg", ImageOptimisationTests.jpeg(1200, 800), content_type="image/jpeg")
        self.assertEqual(self.save_node("products", key, image=photo)["X-Editor-Saved"], "1")
        product.refresh_from_db()
        self.assertEqual(product.image.name, "products/new.webp")
        self.assertIn('src="/media/products/new.webp"', self.product_block(product))
        self.assertEqual(self.save_node("products", key, **{"image-clear": "on"})["X-Editor-Saved"], "1")
        product.refresh_from_db()
        self.assertEqual(product.image.name, "")

    def visible_text(self, url, **headers):
        html = self.client.get(url, follow=True, **headers).content.decode()
        html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S)
        return re.sub(r"<[^>]+>", " ", html)

    def test_editor_pages_have_no_technical_wording(self):
        PublishLog.objects.create(user="owner", ok=True, message="GitHub is rebuilding the site.")
        PublishLog.objects.create(user="owner", ok=False, message="GitHub refused the request (401). Check GITHUB_REPO")
        urls = [(url, {}) for url in ["/dashboard/", "/dashboard/publish/", "/dashboard/account/",
                                      "/dashboard/editor/?lang=id", "/dashboard/editor/?lang=en&part=products"]]
        urls += [(f"/dashboard/editor/{part}/?lang={code}", AJAX) for part in PARTS for code in ("en", "id")]
        for github in (True, False):
            with override_settings(GITHUB_REPO="KopiSangit/site" if github else "", GITHUB_DISPATCH_TOKEN="t" if github else ""):
                for url, headers in urls:
                    text = self.visible_text(url, **headers)
                    for word in ("GitHub", "github", "repo", "media/", "local build", "Mode:", "dist/", "content.json"):
                        self.assertNotIn(word, text, f"{url}: {word}")
        publish = self.visible_text("/dashboard/publish/")
        self.assertIn("Publish puts your saved changes on the website. It takes about 2 minutes.", publish)
        self.assertIn("Published", publish)
        self.assertIn("Didn't start, please try again", publish)

    def test_publish_messages_are_plain(self):
        from unittest import mock
        with override_settings(GITHUB_REPO="KopiSangit/site", GITHUB_DISPATCH_TOKEN="t"):
            with mock.patch("dashboard.publish.dispatch_to_github", return_value=(True, "GitHub is rebuilding")):
                page = self.client.post("/dashboard/publish/", follow=True)
            self.assertContains(page, "Your changes will be on the website in about 2 minutes.")
            with mock.patch("dashboard.publish.dispatch_to_github", return_value=(False, "GitHub refused (401)")):
                with self.assertLogs("dashboard.publish", "WARNING"):
                    page = self.client.post("/dashboard/publish/", follow=True)
            self.assertContains(page, "Publishing didn&#x27;t start.")
            self.assertNotContains(page, "GitHub")
        self.assertEqual(PublishLog.objects.first().message, "GitHub refused (401)")

    def test_price_box_and_checkbox_share_the_form_style(self):
        css = (Path(settings.BASE_DIR) / "static" / "css" / "dashboard.css").read_text()
        self.assertIn(".field input:not([type=checkbox]):not([type=radio]):not([type=file]), .field textarea, .field select", css)
        self.assertIn("scroll-padding-bottom", css)


class LoginsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.admin = User.objects.create_superuser("jason", password="pw-123456!")
        cls.editor = User.objects.create_user("owner", password="pw-123456!", is_staff=True)

    def test_admin_sees_logins_page_and_menu_link(self):
        self.client.force_login(self.admin)
        response = self.client.get("/dashboard/logins/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/dashboard/logins/"')

    def test_editor_cannot_open_logins_or_see_the_link(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get("/dashboard/logins/").status_code, 302)
        self.assertNotContains(self.client.get("/dashboard/"), 'href="/dashboard/logins/"')
        self.assertEqual(self.client.post(f"/dashboard/logins/{self.admin.pk}/remove/").status_code, 302)
        self.assertTrue(get_user_model().objects.filter(username="jason").exists())

    def test_new_editor_sets_own_password_with_one_time_link(self):
        self.client.force_login(self.admin)
        response = self.client.post("/dashboard/logins/", {"username": "siti", "email": "siti@example.com"})
        link = response.context["link"]
        siti = get_user_model().objects.get(username="siti")
        self.assertTrue(siti.is_staff)
        self.assertFalse(siti.is_superuser)
        self.assertFalse(siti.has_usable_password())
        self.client.logout()
        path = link.replace("http://testserver", "")
        form_page = self.client.get(path, follow=True)
        self.assertContains(form_page, "Choose your password")
        self.client.post(form_page.redirect_chain[-1][0], {"new_password1": "Kopi-sangit-2027", "new_password2": "Kopi-sangit-2027"})
        self.assertTrue(self.client.login(username="siti", password="Kopi-sangit-2027"))
        self.client.logout()
        self.assertContains(self.client.get(path, follow=True), "Link expired")

    def test_editor_can_still_edit_content(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get("/dashboard/").status_code, 200)
        self.assertEqual(self.client.get("/dashboard/publish/").status_code, 200)

    def test_admin_can_remove_editor_but_not_admin(self):
        self.client.force_login(self.admin)
        self.client.post(f"/dashboard/logins/{self.editor.pk}/remove/")
        self.assertFalse(get_user_model().objects.filter(username="owner").exists())
        self.assertEqual(self.client.post(f"/dashboard/logins/{self.admin.pk}/remove/").status_code, 404)


class SearchAndSharingTests(TestCase):
    def build(self, **settings_overrides):
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        with override_settings(**settings_overrides):
            call_command("seed_content", stdout=StringIO())
            call_command("build_static", out=str(out), stdout=StringIO())
        return out

    def test_sitemap_robots_and_preview_tags_with_site_url(self):
        out = self.build(SITE_URL="https://kopisangit.pages.dev/", GOOGLE_SITE_VERIFICATION="abc123")
        self.assertIn("Sitemap: https://kopisangit.pages.dev/sitemap.xml", (out / "robots.txt").read_text())
        sitemap = (out / "sitemap.xml").read_text()
        for url in ["https://kopisangit.pages.dev/", "https://kopisangit.pages.dev/id/",
                    "https://kopisangit.pages.dev/products/", "https://kopisangit.pages.dev/ko/activities/"]:
            self.assertIn(f"<loc>{url}</loc>", sitemap)
        page = (out / "id" / "products" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<link rel="canonical" href="https://kopisangit.pages.dev/id/products/">', page)
        self.assertIn('hreflang="zh" href="https://kopisangit.pages.dev/zh/products/"', page)
        self.assertIn('property="og:image" content="https://kopisangit.pages.dev/media/share.jpg"', page)
        self.assertIn('property="og:locale" content="id_ID"', page)
        self.assertIn('name="google-site-verification" content="abc123"', page)
        self.assertTrue((out / "media" / "share.jpg").exists())
        self.assertIn('property="og:image:width" content="1200"', page)
        self.assertIn('<link rel="icon" href="../../favicon.ico" sizes="48x48">', page)
        self.assertIn('<link rel="apple-touch-icon" href="../../apple-touch-icon.png">', page)

    def test_share_card_and_site_icons(self):
        from PIL import Image
        out = self.build(SITE_URL="https://kopisangit.pages.dev/")
        with Image.open(out / "media" / "share.jpg") as card:
            self.assertEqual((card.format, card.size), ("JPEG", (1200, 630)))
            centre = card.convert("RGB").crop((410, 125, 790, 505))
            self.assertGreater(len(set(centre.getdata())), 50)
        with Image.open(out / "favicon.ico") as icon:
            self.assertEqual(icon.format, "ICO")
            self.assertIn((48, 48), icon.info["sizes"])
        with Image.open(out / "apple-touch-icon.png") as touch:
            self.assertEqual(touch.size, (180, 180))

    def test_no_site_url_means_robots_only(self):
        out = self.build(SITE_URL="")
        self.assertTrue((out / "robots.txt").exists())
        self.assertFalse((out / "sitemap.xml").exists())
        self.assertNotIn("og:image", (out / "index.html").read_text(encoding="utf-8"))


class LoginLockoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.admin = User.objects.create_superuser("jason", password="pw-123456!")
        cls.editor = User.objects.create_user("Owner", password="right-pass-1!", is_staff=True)

    def login(self, username, password):
        return self.client.post("/dashboard/login/", {"username": username, "password": password})

    def fail(self, times, username="Owner"):
        for _ in range(times):
            self.assertEqual(self.login(username, "wrong").status_code, 200)

    def test_wrong_password_message(self):
        self.assertContains(self.login("Owner", "wrong"), "Wrong username or password.")

    def test_locks_after_five_wrong_passwords_even_with_the_right_one(self):
        self.fail(5)
        resp = self.login("Owner", "right-pass-1!")
        self.assertContains(resp, "Too many wrong tries. This login is locked for 15 minutes.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_four_wrong_then_right_logs_in_and_resets(self):
        from .models import LoginFailure
        self.fail(4)
        self.assertEqual(self.login("Owner", "right-pass-1!").status_code, 302)
        self.assertFalse(LoginFailure.objects.filter(username="owner").exists())

    def test_username_case_does_not_bypass_the_lock(self):
        self.fail(3, "owner")
        self.fail(2, "OWNER")
        self.assertContains(self.login("Owner", "right-pass-1!"), "locked")

    def test_lock_expires(self):
        from datetime import timedelta

        from django.utils import timezone

        from .models import LoginFailure
        self.fail(5)
        LoginFailure.objects.update(created=timezone.now() - timedelta(minutes=16))
        self.assertEqual(self.login("Owner", "right-pass-1!").status_code, 302)

    def test_other_logins_are_not_affected(self):
        self.fail(5)
        self.assertEqual(self.login("jason", "pw-123456!").status_code, 302)

    def test_admin_sees_lock_and_can_unlock(self):
        self.fail(5)
        self.client.force_login(self.admin)
        page = self.client.get("/dashboard/logins/")
        self.assertContains(page, "Locked (too many wrong passwords)")
        resp = self.client.post(f"/dashboard/logins/{self.editor.pk}/unlock/")
        self.assertEqual(resp.status_code, 302)
        self.client.logout()
        self.assertEqual(self.login("Owner", "right-pass-1!").status_code, 302)

    def test_editor_cannot_unlock(self):
        self.client.force_login(self.editor)
        resp = self.client.post(f"/dashboard/logins/{self.admin.pk}/unlock/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/dashboard/login/", resp["Location"])


class FakeDeepL:
    def __init__(self, reply=None, error=None):
        self.reply, self.error, self.requests = reply, error, []

    def __call__(self, req, timeout=None):
        from unittest import mock
        self.requests.append(req)
        if self.error:
            raise self.error
        body = json.loads(req.data)
        texts = self.reply(body["text"]) if self.reply else [f"[{body['target_lang']}] {t}" for t in body["text"]]
        resp = mock.MagicMock()
        resp.__enter__.return_value = BytesIO(json.dumps({"translations": [{"text": t} for t in texts]}).encode())
        return resp


@override_settings(DEEPL_API_KEY="test-key:fx")
class DeepLTests(SimpleTestCase):

    def run_with(self, fake, texts, language):
        from unittest import mock

        from .translate import translate
        with mock.patch("dashboard.translate.urllib.request.urlopen", fake):
            return translate(texts, language)

    def test_translates_into_the_target_language(self):
        fake = FakeDeepL()
        self.assertEqual(self.run_with(fake, ["Coffee bushes"], "id"), ["[ID] Coffee bushes"])
        req = fake.requests[0]
        self.assertEqual(req.full_url, "https://api-free.deepl.com/v2/translate")
        self.assertEqual(req.get_header("Authorization"), "DeepL-Auth-Key test-key:fx")
        self.assertEqual(json.loads(req.data)["source_lang"], "EN")

    def test_chinese_is_simplified(self):
        fake = FakeDeepL()
        self.run_with(fake, ["Hello"], "zh")
        self.assertEqual(json.loads(fake.requests[0].data)["target_lang"], "ZH-HANS")

    @override_settings(DEEPL_API_KEY="paid-key")
    def test_paid_key_uses_the_paid_address(self):
        fake = FakeDeepL()
        self.run_with(fake, ["Hello"], "ko")
        self.assertEqual(fake.requests[0].full_url, "https://api.deepl.com/v2/translate")

    def test_placeholders_and_symbols_survive(self):
        fake = FakeDeepL(reply=lambda texts: texts)
        result = self.run_with(fake, ["© {year} Kopi Sangit & Co <3", "Question {n} of {total}"], "id")
        self.assertEqual(result, ["© {year} Kopi Sangit & Co <3", "Question {n} of {total}"])
        sent = json.loads(fake.requests[0].data)["text"]
        self.assertIn("<keep>{year}</keep>", sent[0])
        self.assertIn("&amp; Co &lt;3", sent[0])

    def test_empty_text_is_not_sent(self):
        fake = FakeDeepL()
        self.assertEqual(self.run_with(fake, ["", "  "], "id"), ["", "  "])
        self.assertEqual(fake.requests, [])
        self.assertEqual(self.run_with(fake, ["", "Hi"], "id"), ["", "[ID] Hi"])
        self.assertEqual(json.loads(fake.requests[0].data)["text"], ["Hi"])

    @override_settings(DEEPL_API_KEY="")
    def test_missing_key_is_explained(self):
        from .translate import TranslationError
        with self.assertRaisesMessage(TranslationError, "DEEPL_API_KEY is missing"):
            self.run_with(FakeDeepL(), ["Hello"], "id")

    def test_used_up_allowance_is_explained(self):
        import urllib.error

        from .translate import TranslationError
        error = urllib.error.HTTPError("https://api-free.deepl.com", 456, "Quota", {}, None)
        with self.assertRaisesMessage(TranslationError, "free DeepL allowance is used up"):
            self.run_with(FakeDeepL(error=error), ["Hello"], "id")

    def test_offline_is_explained(self):
        import urllib.error

        from .translate import TranslationError
        with self.assertRaisesMessage(TranslationError, "Could not reach DeepL"):
            self.run_with(FakeDeepL(error=urllib.error.URLError("offline")), ["Hello"], "id")


class HandTranslationTests(EditorClient, TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.admin)

    def post_product(self, product, **changes):
        data = {f: getattr(product, f) for f in LIST["products"]["fields"] if f not in ("image", "persona_video", "is_active")}
        data = {k: ("" if v is None else v) for k, v in data.items()}
        data.update(is_active="on" if product.is_active else "", **changes)
        return self.save_item("products", product, data)

    def test_only_free_text_counts_as_translatable(self):
        from .translate import text_fields
        self.assertEqual(text_fields(LIST["products"]), ["name", "badge", "roast_level", "description", "notes"])
        self.assertNotIn("card_type", text_fields(LIST["journey-cards"]))
        self.assertEqual(text_fields(LIST["quiz-results"]), ["name", "coffee", "description"])
        self.assertNotIn("contact_image", text_fields(SINGLE["page-text"]))

    def test_changed_text_in_another_language_is_marked(self):
        from .translate import hand_edited
        product = Product.objects.get(language="id", order=2)
        self.assertEqual(self.post_product(product, name="Kopi Sangit Hitam Pekat", price=99000)["X-Editor-Saved"], "1")
        self.assertEqual(hand_edited(product), {"name"})

    def test_unchanged_save_marks_nothing(self):
        from .translate import hand_edited
        product = Product.objects.get(language="id", order=2)
        self.post_product(product)
        self.assertEqual(hand_edited(product), set())

    def test_english_edits_are_never_marked(self):
        from .translate import hand_edited
        product = Product.objects.get(language="en", order=2)
        self.post_product(product, name="Kopi Sangit Extra Dark")
        self.assertEqual(hand_edited(product), set())

    def test_single_section_edit_is_marked(self):
        from .translate import hand_edited
        hero = Hero.objects.get(language="ko")
        data = {f: getattr(hero, f) for f in SINGLE["hero"]["fields"] if f != "image"}
        data["subtitle"] = "새 부제목"
        self.ed_post("hero", "single:hero", data, lang="ko")
        self.assertEqual(hand_edited(hero), {"subtitle"})

    def test_page_text_edit_is_marked(self):
        from .translate import hand_edited
        text = SiteText.objects.get(language="id")
        data = form_values(text, ["tagline"])
        data["tagline"] = "Kopi dari kebun kami"
        self.ed_post("tagline", "text", data, lang="id")
        self.assertEqual(hand_edited(text), {"tagline"})

    def test_deleting_an_item_forgets_its_marks(self):
        from .models import HandTranslation
        product = Product.objects.get(language="id", order=2)
        self.post_product(product, description="Ditulis ulang dengan tangan.")
        self.assertEqual(HandTranslation.objects.count(), 1)
        self.ed_post("products", f"item:products:{product.pk}", {"action": "delete"}, lang="id")
        self.assertEqual(HandTranslation.objects.count(), 0)


@override_settings(DEEPL_API_KEY="test-key:fx", AUTO_PUBLISH=False)
class TranslateOnSaveTests(EditorClient, TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.admin)
        self.deepl = FakeDeepL()
        patcher = mock.patch("dashboard.translate.urllib.request.urlopen", self.deepl)
        patcher.start()
        self.addCleanup(patcher.stop)

    def post_product(self, product, **changes):
        data = {f: getattr(product, f) for f in LIST["products"]["fields"] if f not in ("image", "persona_video", "is_active")}
        data = {k: ("" if v is None else v) for k, v in data.items()}
        data.update(is_active="on" if product.is_active else "", **changes)
        return self.save_item("products", product, data)

    def names(self, order):
        return dict(Product.objects.filter(order=order).values_list("language", "name"))

    def test_changed_english_text_is_translated_into_every_language(self):
        before = dict(Product.objects.filter(order=2).values_list("language", "description"))
        page = self.post_product(Product.objects.get(language="en", order=2), name="Kopi Sangit Extra Dark")
        self.assertEqual(self.names(2), {
            "en": "Kopi Sangit Extra Dark", "id": "[ID] Kopi Sangit Extra Dark",
            "zh": "[ZH-HANS] Kopi Sangit Extra Dark", "ko": "[KO] Kopi Sangit Extra Dark"})
        self.assertEqual(dict(Product.objects.filter(order=2).values_list("language", "description")), before)
        self.assertEqual([json.loads(r.data)["text"] for r in self.deepl.requests], [["Kopi Sangit Extra Dark"]] * 3)
        self.assertContains(page, "Translated into ID, 中文, 한국어.")

    def test_hand_corrected_text_is_kept(self):
        from .translate import mark_hand_edited
        mark_hand_edited(Product.objects.get(language="id", order=2), ["name"])
        page = self.post_product(Product.objects.get(language="en", order=2), name="Kopi Sangit Extra Dark")
        names = self.names(2)
        self.assertEqual(names["id"], "Kopi Sangit Hitam")
        self.assertEqual(names["ko"], "[KO] Kopi Sangit Extra Dark")
        self.assertContains(page, "corrected by hand: ID: Name.")

    def test_price_only_change_sends_nothing_to_deepl(self):
        self.post_product(Product.objects.get(language="en", order=2), price=99000)
        self.assertEqual(self.deepl.requests, [])

    def test_editing_another_language_sends_nothing_to_deepl(self):
        self.post_product(Product.objects.get(language="id", order=2), name="Kopi Sangit Hitam Pekat")
        self.assertEqual(self.deepl.requests, [])
        self.assertEqual(self.names(2)["en"], "Kopi Sangit Dark")

    def test_single_section_is_translated(self):
        hero = Hero.objects.get(language="en")
        data = {f: getattr(hero, f) for f in SINGLE["hero"]["fields"] if f != "image"}
        data["subtitle"] = "Coffee from Bintan"
        self.ed_post("hero", "single:hero", data)
        self.assertEqual(Hero.objects.get(language="zh").subtitle, "[ZH-HANS] Coffee from Bintan")

    def test_page_text_is_translated(self):
        data = form_values(SiteText.objects.get(language="en"), ["tagline"])
        data["tagline"] = "Coffee from our farm"
        page = self.ed_post("tagline", "text", data)
        self.assertEqual(SiteText.objects.get(language="id").tagline, "[ID] Coffee from our farm")
        self.assertContains(page, "Translated into ID, 中文, 한국어.")

    def test_new_english_item_is_not_translated(self):
        data = {"title": "Bee walk", "price": "IDR 50K", "description": "Meet the bees.", "is_active": "on"}
        self.ed_post("activities", "new:activities", data)
        self.assertEqual(self.deepl.requests, [])
        self.assertFalse(Activity.objects.exclude(language="en").filter(title__contains="Bee walk").exists())

    def test_deepl_failure_still_saves_english(self):
        import urllib.error
        self.deepl.error = urllib.error.URLError("offline")
        page = self.post_product(Product.objects.get(language="en", order=2), name="Kopi Sangit Extra Dark")
        names = self.names(2)
        self.assertEqual((names["en"], names["id"]), ("Kopi Sangit Extra Dark", "Kopi Sangit Hitam"))
        self.assertEqual(page["X-Editor-Saved"], "1")
        self.assertContains(page, "Not translated into ID or the languages after it. Could not reach DeepL.")

    @override_settings(DEEPL_API_KEY="")
    def test_missing_key_still_saves_english(self):
        page = self.post_product(Product.objects.get(language="en", order=2), name="Kopi Sangit Extra Dark")
        self.assertEqual(self.names(2)["en"], "Kopi Sangit Extra Dark")
        self.assertContains(page, "DEEPL_API_KEY is missing")

    def test_too_long_translation_is_not_saved(self):
        self.deepl.reply = lambda texts: ["x" * 200 for _ in texts]
        page = self.post_product(Product.objects.get(language="en", order=2), name="Kopi Sangit Extra Dark")
        self.assertEqual(self.names(2)["id"], "Kopi Sangit Hitam")
        self.assertContains(page, "too long for: ID: Name; 中文: Name; 한국어: Name.")

    def test_journey_link_name_is_never_translated(self):
        step = JourneyStep.objects.get(language="en", order=1)
        before = dict(JourneyStep.objects.filter(order=1).values_list("language", "slug"))
        self.save_item("journey", step, {"title": "Coffee trees", "slug": "coffee-trees", "description": step.description})
        steps = {s.language: s for s in JourneyStep.objects.filter(order=1)}
        self.assertEqual(steps["en"].slug, "coffee-trees")
        self.assertEqual(steps["id"].title, "[ID] Coffee trees")
        self.assertEqual({c: s.slug for c, s in steps.items() if c != "en"}, {c: v for c, v in before.items() if c != "en"})
        self.assertNotIn("coffee-trees", json.dumps([json.loads(r.data) for r in self.deepl.requests]))

    def test_powder_price_and_coffee_are_shared(self):
        product = Product.objects.get(language="en", order=2)
        self.post_product(product, powder_price="120000", bean="excelsa")
        for p in Product.objects.filter(order=2):
            self.assertEqual((p.powder_price, p.bean), (120000, "excelsa"), p.language)

    def test_stage_cards_are_not_translated(self):
        step = JourneyStep.objects.get(language="en", order=1)
        self.ed_post("journey", f"new:journey-cards:{step.pk}", {"card_type": "fact", "title": "Fun fact", "text": "Bees!"})
        self.assertEqual(JourneyCard.objects.filter(step=step).count(), 1)
        self.assertEqual(self.deepl.requests, [])


@override_settings(DEEPL_API_KEY="test-key:fx", AUTO_PUBLISH=False)
class TranslateButtonTests(EditorClient, TestCase):
    BUTTON = 'value="translate">Translate from English</button>'

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", verbosity=0)
        cls.admin = get_user_model().objects.create_user("owner", password="pw-123456!", is_staff=True)

    def setUp(self):
        self.client.force_login(self.admin)
        self.deepl = FakeDeepL()
        patcher = mock.patch("dashboard.translate.urllib.request.urlopen", self.deepl)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.en = Product.objects.get(language="en", order=2)
        self.id = Product.objects.get(language="id", order=2)

    def translate(self, part, block, lang="id"):
        return self.ed_post(part, block, {"action": "translate"}, lang=lang)

    def block(self, html, key):
        start = html.index(f'data-block="{key}"')
        nxt = html.find('data-block="', start + 1)
        return html[start:nxt if nxt != -1 else None]

    def test_button_only_on_other_languages(self):
        products = Product.objects.filter(language="id").count()
        self.assertContains(self.ed_get("products", "id"), self.BUTTON, count=products + 1)
        self.assertContains(self.ed_get("hero", "zh"), self.BUTTON, count=2)
        self.assertNotContains(self.ed_get("products", "en"), self.BUTTON)
        self.assertNotContains(self.ed_get("hero", "en"), self.BUTTON)
        html = self.ed_get("products", "id").content.decode()
        self.assertNotIn(self.BUTTON, self.block(html, "new:products"))
        self.assertIn(self.BUTTON, self.block(html, f"item:products:{self.id.pk}"))
        step = JourneyStep.objects.get(language="id", order=1)
        card = JourneyCard.objects.create(step=step, card_type="fact", title="Fakta", text="Lebah!")
        html = self.ed_get("journey", "id").content.decode()
        self.assertIn(self.BUTTON, self.block(html, f"item:journey:{step.pk}"))
        self.assertNotIn(self.BUTTON, self.block(html, f"item:journey-cards:{card.pk}"))
        self.assertNotIn(self.BUTTON, self.block(self.ed_get("contact", "id").content.decode(), "contact"))

    def test_panel_lists_hand_corrected_fields(self):
        from .translate import mark_hand_edited
        mark_hand_edited(self.id, ["name", "description"])
        html = self.ed_get("products", "id").content.decode()
        self.assertIn("<strong>Name, Description</strong>", self.block(html, f"item:products:{self.id.pk}"))
        self.assertIn("None of this ID text was corrected by hand", self.block(html, "text"))

    def test_button_replaces_all_text_and_clears_marks(self):
        from .translate import hand_edited, mark_hand_edited
        mark_hand_edited(self.id, ["name"])
        page = self.translate("products", f"item:products:{self.id.pk}")
        self.assertEqual((page["X-Editor-Block"], page["X-Editor-Saved"]), (f"item:products:{self.id.pk}", "1"))
        self.id.refresh_from_db()
        self.assertEqual(self.id.name, f"[ID] {self.en.name}")
        self.assertEqual(self.id.description, f"[ID] {self.en.description}")
        self.assertEqual(self.id.price, self.en.price)
        self.assertEqual(hand_edited(self.id), set())
        self.assertContains(page, "Translated from English.")
        self.assertContains(page, f"[ID] {self.en.name}")

    def test_single_section_button(self):
        self.translate("hero", "single:hero", lang="ko")
        en, ko = Hero.objects.get(language="en"), Hero.objects.get(language="ko")
        self.assertEqual(ko.title, f"[KO] {en.title}")

    def test_page_text_button_only_translates_its_part(self):
        en, before = SiteText.objects.get(language="en"), SiteText.objects.get(language="id")
        self.translate("tagline", "text")
        after = SiteText.objects.get(language="id")
        self.assertEqual(after.tagline, f"[ID] {en.tagline}")
        self.assertEqual(after.products_title, before.products_title)
        self.assertEqual([json.loads(r.data)["text"] for r in self.deepl.requests], [[en.tagline]])

    def test_english_cannot_be_translated(self):
        self.assertEqual(self.translate("products", f"item:products:{self.en.pk}", lang="en").status_code, 404)
        self.assertEqual(self.translate("hero", "single:hero", lang="en").status_code, 404)
        self.assertEqual(self.translate("header", "text", lang="en").status_code, 404)

    def test_stage_cards_cannot_be_translated(self):
        step = JourneyStep.objects.get(language="id", order=1)
        card = JourneyCard.objects.create(step=step, card_type="fact", title="Fakta", text="Lebah!")
        self.assertEqual(self.translate("journey", f"item:journey-cards:{card.pk}").status_code, 404)

    def test_needs_post(self):
        self.client.get(f"/dashboard/editor/products/?lang=id&block=item:products:{self.id.pk}&action=translate", **AJAX)
        self.assertEqual(self.deepl.requests, [])
        self.id.refresh_from_db()
        self.assertEqual(self.id.name, "Kopi Sangit Hitam")

    def test_deepl_failure_changes_nothing(self):
        import urllib.error
        from .translate import hand_edited, mark_hand_edited
        mark_hand_edited(self.id, ["name"])
        self.deepl.error = urllib.error.URLError("offline")
        page = self.translate("products", f"item:products:{self.id.pk}")
        self.assertEqual(page["X-Editor-Saved"], "")
        self.id.refresh_from_db()
        self.assertEqual(self.id.name, "Kopi Sangit Hitam")
        self.assertEqual(hand_edited(self.id), {"name"})
        self.assertContains(page, "Nothing was changed. Could not reach DeepL.")
        self.assertContains(page, "<details", count=1)
        self.assertContains(page, " open>", count=1)

    @override_settings(DEEPL_API_KEY="")
    def test_missing_key_is_shown_in_the_block(self):
        page = self.translate("products", f"item:products:{self.id.pk}")
        self.assertEqual(page["X-Editor-Saved"], "")
        self.assertContains(page, "Nothing was changed. Automatic translation is not set up: DEEPL_API_KEY is missing.")
        self.assertContains(page, 'class="message message--error"')
        self.assertEqual(self.deepl.requests, [])

    def test_too_long_field_keeps_text_and_mark(self):
        from .translate import hand_edited, mark_hand_edited
        mark_hand_edited(self.id, ["name", "description"])
        self.deepl.reply = lambda texts: ["x" * 200 if t == self.en.name else f"[ID] {t}" for t in texts]
        page = self.translate("products", f"item:products:{self.id.pk}")
        self.id.refresh_from_db()
        self.assertEqual(self.id.name, "Kopi Sangit Hitam")
        self.assertEqual(self.id.description, f"[ID] {self.en.description}")
        self.assertEqual(hand_edited(self.id), {"name"})
        self.assertContains(page, "too long for: Name. Those kept their old text.")

    def test_without_javascript_messages_show_after_redirect(self):
        page = self.client.post("/dashboard/editor/products/?lang=id", {
            "lang": "id", "page": "products", "block": f"item:products:{self.id.pk}", "action": "translate"}, follow=True)
        self.assertContains(page, "Translated from English.")


@override_settings(SITE_URL="https://kopisangit.pages.dev/")
class DraftPreviewTests(TestCase):
    BAR = "Preview – not live yet. Publish to put these changes on the website."

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", stdout=StringIO())
        users = get_user_model().objects
        cls.editor = users.create_user("siti", password="x", is_staff=True)
        cls.visitor = users.create_user("visitor", password="x")

    def test_public_pages_always_go_to_the_live_site(self):
        for user in [None, self.visitor, self.editor]:
            if user:
                self.client.force_login(user)
            for path in ["/", "/id/", "/products/", "/id/activities/", "/?ref=qr-table"]:
                with self.subTest(path=path, user=user):
                    response = self.client.get(path)
                    self.assertEqual(response.status_code, 302)
                    self.assertEqual(response["Location"], f"https://kopisangit.pages.dev{path}")

    def test_without_site_url_public_pages_go_to_the_dashboard(self):
        with override_settings(SITE_URL=""):
            response = self.client.get("/id/")
        self.assertRedirects(response, "/dashboard/", fetch_redirect_response=False)

    def test_preview_needs_a_dashboard_login(self):
        for user in [None, self.visitor]:
            if user:
                self.client.force_login(user)
            response = self.client.get("/dashboard/preview/id/")
            self.assertEqual(response.status_code, 302)
            self.assertIn("/dashboard/login/", response["Location"])

    def test_staff_sees_the_preview_with_a_bar(self):
        self.client.force_login(self.editor)
        for path in ["", "id/", "products/", "id/activities/", "ko/products/"]:
            with self.subTest(path=path):
                response = self.client.get(f"/dashboard/preview/{path}")
                self.assertContains(response, self.BAR)
                self.assertContains(response, 'href="/dashboard/"')
                self.assertContains(response, '<meta name="robots" content="noindex, nofollow">')

    def test_staff_sees_drafts(self):
        Hero.objects.filter(language="en").update(title="Draft title")
        self.client.force_login(self.editor)
        self.assertContains(self.client.get("/dashboard/preview/"), "Draft title")

    def test_preview_links_stay_in_the_preview(self):
        self.client.force_login(self.editor)
        html = self.client.get("/dashboard/preview/id/").content.decode()
        self.assertIn('static/css/site.css', html)
        response = self.client.get("/dashboard/preview/static/css/site.css")
        self.assertEqual(response["Location"], "/static/css/site.css")
        response = self.client.get("/dashboard/preview/media/products/a.jpg")
        self.assertEqual(response["Location"], "/media/products/a.jpg")

    def test_unknown_preview_language_is_404(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get("/dashboard/preview/xx/").status_code, 404)

    def test_dashboard_buttons_point_to_preview_and_live_site(self):
        self.client.force_login(self.editor)
        html = self.client.get("/dashboard/").content.decode()
        self.assertIn('href="/dashboard/preview/id/"', html)
        self.assertIn('href="https://kopisangit.pages.dev/" target="_blank">View site', html)

    def test_every_response_is_noindex(self):
        self.client.force_login(self.editor)
        for path in ["/", "/dashboard/", "/dashboard/login/"]:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path)["X-Robots-Tag"], "noindex, nofollow")
        self.client.logout()
        for path in ["/", "/dashboard/login/", "/dashboard/"]:
            with self.subTest(path=path, anonymous=True):
                self.assertEqual(self.client.get(path)["X-Robots-Tag"], "noindex, nofollow")

    def test_login_page_still_open(self):
        self.assertEqual(self.client.get("/dashboard/login/").status_code, 200)

    def test_static_build_has_no_bar_or_noindex(self):
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        call_command("build_static", out=str(out), stdout=StringIO())
        for page in ["index.html", "id/index.html", "products/index.html", "id/activities/index.html"]:
            with self.subTest(page=page):
                html = (out / page).read_text(encoding="utf-8")
                self.assertNotIn("preview-bar", html)
                self.assertNotIn('name="robots"', html)


@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False)
class EditorTests(TestCase):
    AJAX = {"HTTP_X_REQUESTED_WITH": "XMLHttpRequest"}

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", stdout=StringIO())
        users = get_user_model().objects
        cls.editor = users.create_user("siti", password="x", is_staff=True)
        cls.visitor = users.create_user("visitor", password="x")

    def setUp(self):
        self.client.force_login(self.editor)

    def post(self, part, block, data=None, lang="en", **extra):
        payload = {"lang": lang, "page": "", "block": block, **(data or {})}
        return self.client.post(f"/dashboard/editor/{part}/?lang={lang}", payload, **self.AJAX, **extra)

    def values(self, obj, fields):
        data = {}
        for name in fields:
            value = getattr(obj, name)
            if hasattr(value, "name"):
                continue
            if isinstance(value, bool):
                if value:
                    data[name] = "on"
                continue
            data[name] = "" if value is None else value
        return data

    def text_fields(self, part):
        return next(b[1] for b in PARTS[part]["blocks"] if b[0] == "text")

    def test_editor_needs_a_dashboard_login(self):
        self.client.logout()
        for user in [None, self.visitor]:
            if user:
                self.client.force_login(user)
            for url in ["/dashboard/editor/", "/dashboard/editor/hero/?lang=en"]:
                with self.subTest(url=url, user=user):
                    response = self.client.get(url, **self.AJAX)
                    self.assertEqual(response.status_code, 302)
                    self.assertIn("/dashboard/login/", response["Location"])

    def test_editor_is_first_in_the_menu_and_on_the_overview(self):
        html = self.client.get("/dashboard/").content.decode()
        nav = html[html.index('class="sidebar__nav"'):]
        self.assertLess(nav.index("Edit website"), nav.index("Overview"))
        self.assertIn('href="/dashboard/editor/"', html)
        self.assertEqual(self.client.get("/dashboard/editor/").status_code, 200)

    def test_every_page_text_field_belongs_to_exactly_one_part(self):
        mapped = [name for part in PARTS for b in PARTS[part]["blocks"] if b[0] == "text" for name in b[1]]
        self.assertEqual(len(mapped), len(set(mapped)), "a field is in two parts")
        self.assertEqual(sorted(mapped), sorted(SINGLE["page-text"]["fields"]))

    def test_each_panel_shows_every_field_of_its_part(self):
        for part, cfg in PARTS.items():
            html = self.client.get(f"/dashboard/editor/{part}/?lang=id", **self.AJAX).content.decode()
            for block in cfg["blocks"]:
                kind = block[0]
                if kind == "text":
                    names = block[1]
                elif kind == "single":
                    names = SINGLE[block[1]]["fields"]
                elif kind == "contact":
                    names = ["whatsapp_number", "email", "maps_embed", "quiz_whatsapp_message"]
                else:
                    lst = LIST[block[1]]
                    names = lst["fields"]
                    count = lst["model"].objects.filter(language="id").count()
                    self.assertEqual(html.count(f'data-block="item:{block[1]}:'), count, (part, block))
                    child = lst.get("child")
                    if child:
                        self.assertEqual(html.count(f'data-block="list:{child["section"]}:'), count)
                        cards = LIST[child["section"]]["model"].objects.filter(language="id").count()
                        self.assertEqual(html.count(f'data-block="item:{child["section"]}:'), cards)
                for name in names:
                    with self.subTest(part=part, field=name):
                        self.assertIn(f'name="{name}"', html)

    def test_saving_page_text_changes_only_that_language(self):
        fields = self.text_fields("journey")
        data = self.values(SiteText.objects.get(language="id"), fields)
        data["journey_title"] = "Dari Kebun ke Cangkir!"
        response = self.post("journey", "text", data, lang="id")
        self.assertEqual(response["X-Editor-Saved"], "1")
        self.assertEqual(response["X-Editor-Block"], "text")
        self.assertContains(response, "Saved")
        self.assertEqual(SiteText.objects.get(language="id").journey_title, "Dari Kebun ke Cangkir!")
        self.assertNotEqual(SiteText.objects.get(language="en").journey_title, "Dari Kebun ke Cangkir!")

    def test_saving_page_text_shows_errors_next_to_the_field(self):
        data = self.values(SiteText.objects.get(language="en"), self.text_fields("journey"))
        data["journey_title"] = ""
        response = self.post("journey", "text", data)
        self.assertEqual(response["X-Editor-Saved"], "0")
        self.assertContains(response, "field--error")
        self.assertContains(response, "This field is required.")
        self.assertNotEqual(SiteText.objects.get(language="en").journey_title, "")

    def test_saving_the_hero_in_the_panel(self):
        hero = Hero.objects.get(language="ko")
        data = self.values(hero, SINGLE["hero"]["fields"])
        data["title"] = "새 제목"
        response = self.post("hero", "single:hero", data, lang="ko")
        self.assertEqual(response["X-Editor-Saved"], "1")
        self.assertEqual(Hero.objects.get(language="ko").title, "새 제목")
        self.assertNotEqual(Hero.objects.get(language="en").title, "새 제목")
        self.assertFalse(PublishLog.objects.exists())

    def test_product_price_uses_rupiah_parsing(self):
        product = Product.objects.filter(language="id").first()
        data = self.values(product, LIST["products"]["fields"])
        data["price"] = "1,5"
        response = self.post("products", f"item:products:{product.pk}", data, lang="id")
        self.assertEqual(response["X-Editor-Saved"], "0")
        self.assertContains(response, "Type the full price, e.g. 150.000")
        self.assertContains(response, " open")
        data["price"] = "Rp 175.000"
        response = self.post("products", f"item:products:{product.pk}", data, lang="id")
        self.assertEqual(response["X-Editor-Saved"], "1")
        product.refresh_from_db()
        self.assertEqual(product.price, 175000)

    def test_add_move_and_delete_from_the_panel(self):
        before = list(Statistic.objects.filter(language="id").values_list("pk", flat=True))
        response = self.post("stats", "new:statistics", {"value": "99", "label": "Uji"}, lang="id")
        self.assertEqual(response["X-Editor-Block"], "list:statistics")
        self.assertContains(response, "Added")
        new = Statistic.objects.get(language="id", label="Uji")
        self.assertEqual(new.order, len(before) + 1)
        self.post("stats", f"item:statistics:{new.pk}", {"action": "up"}, lang="id")
        new.refresh_from_db()
        self.assertEqual(new.order, len(before))
        response = self.post("stats", f"item:statistics:{new.pk}", {"action": "delete"}, lang="id")
        self.assertContains(response, "Deleted the statistic")
        self.assertEqual(list(Statistic.objects.filter(language="id").values_list("pk", flat=True)), before)
        self.assertEqual(list(Statistic.objects.filter(language="id").values_list("order", flat=True)),
                         list(range(1, len(before) + 1)))

    def test_adding_with_bad_input_keeps_the_form_open_with_errors(self):
        response = self.post("stats", "new:statistics", {"value": "", "label": "Uji"}, lang="id")
        self.assertEqual(response["X-Editor-Block"], "new:statistics")
        self.assertEqual(response["X-Editor-Saved"], "0")
        self.assertContains(response, "This field is required.")
        self.assertFalse(Statistic.objects.filter(label="Uji").exists())

    def test_stage_cards_are_added_under_their_stage(self):
        step = JourneyStep.objects.get(language="id", order=2)
        response = self.post("journey", f"new:journey-cards:{step.pk}",
                             {"card_type": "fact", "title": "Fakta", "text": "Teks"}, lang="id")
        self.assertEqual(response["X-Editor-Block"], f"list:journey-cards:{step.pk}")
        self.assertTrue(step.cards.filter(title="Fakta", language="id").exists())

    def test_changing_a_link_name_in_the_panel_warns(self):
        step = JourneyStep.objects.get(language="en", order=1)
        data = self.values(step, LIST["journey"]["fields"])
        data["slug"] = "new-name"
        response = self.post("journey", f"item:journey:{step.pk}", data)
        self.assertContains(response, "You changed the link name.")
        self.assertContains(response, "?ref=qr-new-name#new-name")

    def test_a_part_only_saves_its_own_sections(self):
        product = Product.objects.filter(language="en").first()
        data = self.values(product, LIST["products"]["fields"])
        self.assertEqual(self.post("hero", f"item:products:{product.pk}", data).status_code, 404)
        self.assertEqual(self.post("hero", "contact", {}).status_code, 404)
        self.assertEqual(self.post("nope", "text", {}).status_code, 404)
        other = Product.objects.filter(language="id").first()
        self.assertEqual(self.post("products", f"item:products:{other.pk}", data, lang="en").status_code, 404)

    def test_contact_details_are_shared(self):
        data = self.values(ContactDetails.objects.get(pk=1), ["whatsapp_number", "whatsapp_display", "email",
                                                               "instagram_handle", "location_name"])
        data["email"] = "not an email"
        self.assertContains(self.post("contact", "contact", data, lang="zh"), "Enter a valid email address.")
        data["email"] = "farm@example.com"
        self.assertEqual(self.post("contact", "contact", data, lang="zh")["X-Editor-Saved"], "1")
        self.assertEqual(ContactDetails.objects.get(pk=1).email, "farm@example.com")

    def test_without_javascript_forms_still_save(self):
        hero = Hero.objects.get(language="en")
        data = {"lang": "en", "page": "", "block": "single:hero", **self.values(hero, SINGLE["hero"]["fields"])}
        data["title"] = ""
        response = self.client.post("/dashboard/editor/hero/?lang=en", data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        self.assertContains(response, 'id="editor-frame"')
        data["title"] = "Plain post"
        response = self.client.post("/dashboard/editor/hero/?lang=en", data)
        self.assertRedirects(response, "/dashboard/editor/?lang=en&part=hero", fetch_redirect_response=False)
        self.assertEqual(Hero.objects.get(language="en").title, "Plain post")

    def test_preview_frame_follows_language_and_page(self):
        cases = {
            "?lang=en": "/dashboard/preview/?edit=1",
            "?lang=id": "/dashboard/preview/id/?edit=1",
            "?lang=en&page=products": "/dashboard/preview/products/?edit=1",
            "?lang=ko&page=activities": "/dashboard/preview/ko/activities/?edit=1",
            "?lang=zh&part=products": "/dashboard/preview/zh/products/?edit=1&amp;part=products",
            "?lang=id&page=activities&part=hero": "/dashboard/preview/id/?edit=1&amp;part=hero",
        }
        for query, src in cases.items():
            with self.subTest(query=query):
                html = self.client.get(f"/dashboard/editor/{query}").content.decode()
                self.assertIn(f'src="{src}"', html)
        html = self.client.get("/dashboard/editor/?lang=id&page=products").content.decode()
        self.assertIn('data-part="products"', html)
        self.assertNotIn('data-part="hero"', html)

    def test_edit_buttons_only_in_the_editor_preview(self):
        edit = self.client.get("/dashboard/preview/id/?edit=1")
        self.assertContains(edit, "ks-edit-parts")
        self.assertContains(edit, '"selector": "#kebun"')
        self.assertNotContains(edit, "preview-bar")
        self.assertEqual(edit["X-Frame-Options"], "SAMEORIGIN")
        for path in ["/dashboard/preview/", "/dashboard/preview/id/products/"]:
            with self.subTest(path=path):
                plain = self.client.get(path)
                self.assertNotContains(plain, "ks-edit")
                self.assertContains(plain, "preview-bar")
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        call_command("build_static", out=str(out), stdout=StringIO())
        for page in out.rglob("*.html"):
            with self.subTest(page=str(page)):
                self.assertNotIn("ks-edit", page.read_text(encoding="utf-8"))



@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False, GITHUB_REPO="", GITHUB_DISPATCH_TOKEN="")
class ChangesSincePublishTests(EditorClient, TestCase):
    EMPTY = "No changes since the last publish — the website is up to date."
    NOTE = "Compared with the last saved copy of the website."

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", stdout=StringIO())
        cls.editor = get_user_model().objects.create_user("siti", password="x", is_staff=True)

    def setUp(self):
        self.client.force_login(self.editor)
        from . import changes
        self.changes = changes
        changes.save_snapshot(PublishLog.objects.create(user="siti", ok=True))

    def lines(self):
        return self.changes.pending_changes()

    def find(self, **match):
        return [line for line in self.lines() if all(line.get(k) == v for k, v in match.items())]

    def overview(self):
        return self.client.get("/dashboard/").content.decode()

    def test_nothing_changed_right_after_publish(self):
        self.assertEqual(self.lines(), [])
        html = self.overview()
        self.assertIn("Changes since last publish", html)
        self.assertIn(self.EMPTY, html)
        self.assertNotIn(self.NOTE, html)
        self.assertNotIn("has-changes", self.client.get("/dashboard/editor/").content.decode())
        self.assertNotIn("Content</h2>", html)

    def test_field_change_in_its_part_and_language_with_a_link(self):
        step = JourneyStep.objects.get(language="id", order=2)
        old = step.title
        step.title = "Sangrai Manual Baru"
        step.save()
        self.assertEqual(self.find(), [{"part": "journey", "lang": "id", "item": "Sangrai Manual Baru",
                                        "field": "Title", "old": old, "new": "Sangrai Manual Baru"}])
        html = self.overview()
        self.assertIn("<h3 class=\"changes__title\">Farm to cup</h3>", html)
        self.assertIn('<span class="changes__badge">ID</span>', html)
        self.assertIn('href="/dashboard/editor/?lang=id&amp;part=journey"', html)
        self.assertIn(f"<del>{old}</del>", html)
        self.assertIn("<ins>Sangrai Manual Baru</ins>", html)
        self.assertIn("has-changes", self.client.get("/dashboard/editor/").content.decode())

    def test_price_page_text_and_long_text(self):
        Product.objects.filter(language="en", order=1).update(price=175000, description="word " * 40)
        SiteText.objects.filter(language="zh").update(tagline="新的标语")
        price = self.find(field="Beans price")[0]
        self.assertEqual((price["part"], price["lang"], price["old"], price["new"]), ("products", "en", "Rp150.000", "Rp175.000"))
        description = self.find(field="Description", part="products")[0]
        self.assertLessEqual(len(description["new"]), 60)
        self.assertTrue(description["new"].endswith("…"))
        tagline = self.find(part="tagline")[0]
        self.assertEqual((tagline["lang"], tagline["item"], tagline["new"]), ("zh", "Page text", "新的标语"))
        html = self.overview()
        self.assertIn('href="/dashboard/editor/?lang=en&amp;page=products&amp;part=products"', html)
        self.assertIn('<span class="changes__badge">中文</span>', html)

    def test_added_removed_and_reordered_items(self):
        self.ed_post("stats", "new:statistics", {"value": "99", "label": "Uji"}, lang="id")
        gone = Statistic.objects.get(language="en", order=2)
        self.ed_post("stats", f"item:statistics:{gone.pk}", {"action": "delete"})
        self.assertEqual(self.find(part="stats", lang="id"), [{"part": "stats", "lang": "id", "item": "Added: 99 Uji"}])
        self.assertEqual(self.find(part="stats", lang="en"), [{"part": "stats", "lang": "en",
                                                              "item": f"Removed: {gone.value} {gone.label}"}])
        last = AboutFeature.objects.filter(language="ko").order_by("order").last()
        self.ed_post("about", f"item:about-features:{last.pk}", {"action": "up"}, lang="ko")
        self.assertEqual(self.find(part="about"), [{"part": "about", "lang": "ko", "item": "About features",
                                                    "text": "Order changed"}])
        step = JourneyStep.objects.get(language="id", order=1)
        for title in ("Satu", "Dua"):
            JourneyCard.objects.create(step=step, language="id", title=title, text="x")
        self.changes.save_snapshot(PublishLog.objects.create(ok=True))
        second = JourneyCard.objects.get(title="Dua")
        self.ed_post("journey", f"item:journey-cards:{second.pk}", {"action": "up"}, lang="id")
        self.assertEqual(self.find(), [{"part": "journey", "lang": "id", "item": f"Cards of {step.title}",
                                        "text": "Order changed"}])
        html = self.overview()
        self.assertIn("Order changed", html)

    def test_photo_changed_and_removed(self):
        Hero.objects.filter(language="en").update(image="hero/other.webp")
        Product.objects.filter(language="id", order=1).update(image="")
        Product.objects.filter(language="ko", order=1).update(persona_video="products/personas/x.mp4")
        self.assertEqual([(l["part"], l["lang"], l["item"], l["field"], l["text"]) for l in self.lines()], [
            ("hero", "en", "Hero banner", "Image", "photo changed"),
            ("products", "id", Product.objects.get(language="id", order=1).name, "Image", "photo removed"),
            ("products", "ko", Product.objects.get(language="ko", order=1).name, "Persona video (MP4)", "video added"),
        ])
        self.assertNotIn("hero/other.webp", self.overview())

    def test_contact_details_count_for_all_languages(self):
        details = ContactDetails.objects.get(pk=1)
        data = form_values(details, ["whatsapp_number", "whatsapp_display", "email", "instagram_handle",
                                     "location_name", "location_address", "maps_link", "maps_embed",
                                     "google_review_url", "quiz_whatsapp_message"])
        data["whatsapp_display"] = "+62 811-0000-0000"
        self.ed_post("contact", "contact", data, lang="id")
        self.assertTrue(self.changes.pending_changes())
        from .publish import has_unpublished_changes
        self.assertTrue(has_unpublished_changes())
        line = self.find()[0]
        self.assertEqual((line["part"], line["lang"], line["item"], line["new"]),
                         ("contact", None, "Contact details", "+62 811-0000-0000"))
        html = self.overview()
        self.assertIn('<span class="changes__badge">All languages</span>', html)
        self.assertIn('href="/dashboard/editor/?lang=en&amp;part=contact"', html)

    def test_delete_counts_as_unpublished_and_publish_clears_it(self):
        from .publish import has_unpublished_changes, publish
        self.assertFalse(has_unpublished_changes())
        Statistic.objects.filter(language="ko", order=1).delete()
        self.assertTrue(has_unpublished_changes())
        with mock.patch("dashboard.publish.publish_locally", return_value=(True, "built")):
            publish("siti")
        self.assertFalse(has_unpublished_changes())
        self.assertIn(self.EMPTY, self.overview())

    def test_bookkeeping_fields_are_ignored(self):
        Hero.objects.filter(language="en").update(updated_at="2000-01-01T00:00:00Z")
        JourneyStep.objects.filter(language="en", order=1).update(legacy_number=9)
        Statistic.objects.filter(language="en").update(order=F("order") + 10)
        self.assertEqual(self.lines(), [])

    def test_long_lists_are_cut(self):
        Statistic.objects.update(label="Changed label")
        QuizQuestion.objects.update(question="Changed question?")
        Activity.objects.update(description="Changed description.")
        total = len(self.lines())
        self.assertGreater(total, 50)
        html = self.overview()
        self.assertEqual(html.count('class="changes__line"'), 50)
        self.assertIn(f"and {total - 50} more", html)
        publish = self.client.get("/dashboard/publish/").content.decode()
        self.assertIn("You are about to publish these changes", publish)
        self.assertEqual(publish.count('class="changes__line"'), 15)
        self.assertIn(f"and {total - 15} more", publish)
        self.assertLess(publish.index("You are about to publish"), publish.index("Publish now"))

    def test_publish_page_when_up_to_date(self):
        publish = self.client.get("/dashboard/publish/").content.decode()
        self.assertIn(self.EMPTY, publish)
        self.assertNotIn("You are about to publish", publish)

    def test_overview_loads_each_model_once(self):
        Statistic.objects.filter(language="en", order=1).update(label="x")
        from site_content.management.commands.export_content import MODELS
        with self.assertNumQueries(len(MODELS) + 1):
            self.changes.pending_changes()


@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False)
class PublishSnapshotTests(EditorClient, TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", stdout=StringIO())
        cls.editor = get_user_model().objects.create_user("siti", password="x", is_staff=True)

    def setUp(self):
        self.client.force_login(self.editor)

    def snapshots(self):
        from .models import PublishSnapshot
        return PublishSnapshot.objects.all()

    def test_dispatch_stores_a_snapshot_and_a_failure_does_not(self):
        from .changes import current_content
        with override_settings(GITHUB_REPO="KopiSangit/site", GITHUB_DISPATCH_TOKEN="t"):
            with mock.patch("dashboard.publish.dispatch_to_github", return_value=(False, "refused")):
                with self.assertLogs("dashboard.publish", "WARNING"):
                    self.client.post("/dashboard/publish/")
            self.assertFalse(self.snapshots().exists())
            with mock.patch("dashboard.publish.dispatch_to_github", return_value=(True, "ok")):
                self.client.post("/dashboard/publish/")
            snapshot = self.snapshots().get()
            self.assertTrue(snapshot.log.ok)
            self.assertEqual(snapshot.content, current_content())
            self.assertIn("site_content.contactdetails", {row["model"] for row in snapshot.content})
            Hero.objects.filter(language="en").update(title="Later")
            with mock.patch("dashboard.publish.dispatch_to_github", return_value=(True, "ok")):
                self.client.post("/dashboard/publish/")
            self.assertEqual(self.snapshots().count(), 1)
            hero = next(r for r in self.snapshots().get().content if r["model"] == "site_content.hero"
                        and r["fields"]["language"] == "en")
            self.assertEqual(hero["fields"]["title"], "Later")

    def test_local_build_and_auto_publish_store_a_snapshot(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        with override_settings(STATIC_BUILD_DIR=tmp / "dist", BASE_DIR=tmp, GITHUB_REPO="", GITHUB_DISPATCH_TOKEN=""):
            from .publish import has_unpublished_changes, publish
            self.assertTrue(publish("siti")[0])
            self.assertEqual(self.snapshots().count(), 1)
            self.assertFalse(has_unpublished_changes())
            with override_settings(AUTO_PUBLISH=True), \
                    mock.patch("dashboard.publish.publish_locally", return_value=(True, "built")):
                hero = Hero.objects.get(language="id")
                data = form_values(hero, SINGLE["hero"]["fields"])
                data["title"] = "Judul baru"
                self.ed_post("hero", "single:hero", data, lang="id")
            self.assertEqual(PublishLog.objects.filter(ok=True).count(), 2)
            self.assertEqual(self.snapshots().count(), 1)
            self.assertFalse(has_unpublished_changes())

    def test_without_a_snapshot_the_saved_copy_is_the_baseline(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        call_command("export_content", out=str(tmp / "content" / "content.json"), stdout=StringIO())
        with override_settings(BASE_DIR=tmp):
            html = self.client.get("/dashboard/").content.decode()
            self.assertIn("Compared with the last saved copy of the website.", html)
            self.assertIn("No changes since the last publish", html)
            Statistic.objects.filter(language="en", order=1).update(value="77")
            html = self.client.get("/dashboard/").content.decode()
            self.assertIn("<ins>77</ins>", html)
            self.assertIn("Compared with the last saved copy of the website.", self.client.get("/dashboard/publish/").content.decode())
        with override_settings(BASE_DIR=tmp / "missing"):
            from .changes import pending_changes
            lines = pending_changes()
            self.assertTrue(lines)
            self.assertTrue(all(line["item"].startswith("Added: ") for line in lines))


@override_settings(PUBLIC_PAGES_REDIRECT=False, AUTO_PUBLISH=False, DEEPL_API_KEY="test-key:fx")
class EditorTranslationTests(TestCase):
    AJAX = {"HTTP_X_REQUESTED_WITH": "XMLHttpRequest"}

    @classmethod
    def setUpTestData(cls):
        call_command("seed_content", stdout=StringIO())
        cls.editor = get_user_model().objects.create_user("siti", password="x", is_staff=True)

    def setUp(self):
        from unittest import mock
        self.client.force_login(self.editor)
        self.deepl = FakeDeepL()
        patcher = mock.patch("dashboard.translate.urllib.request.urlopen", self.deepl)
        patcher.start()
        self.addCleanup(patcher.stop)

    def post(self, part, block, data, lang="en"):
        payload = {"lang": lang, "page": "", "block": block, **data}
        return self.client.post(f"/dashboard/editor/{part}/?lang={lang}", payload, **self.AJAX)

    def values(self, obj, fields):
        data = {}
        for name in fields:
            value = getattr(obj, name)
            if hasattr(value, "name"):
                continue
            if isinstance(value, bool):
                if value:
                    data[name] = "on"
                continue
            data[name] = "" if value is None else value
        return data

    def test_editor_product_save_syncs_and_translates(self):
        product = Product.objects.get(language="en", order=2)
        data = self.values(product, LIST["products"]["fields"])
        data.update(name="Kopi Sangit Extra Dark", price="99.000")
        response = self.post("products", f"item:products:{product.pk}", data)
        self.assertEqual(response["X-Editor-Saved"], "1")
        for p in Product.objects.filter(order=2).exclude(language="en"):
            self.assertEqual(p.price, 99000, p.language)
        self.assertEqual(Product.objects.get(language="id", order=2).name, "[ID] Kopi Sangit Extra Dark")

    def test_editor_single_and_page_text_translate(self):
        hero = Hero.objects.get(language="en")
        data = self.values(hero, SINGLE["hero"]["fields"])
        data["subtitle"] = "Coffee from Bintan"
        self.post("hero", "single:hero", data)
        self.assertEqual(Hero.objects.get(language="ko").subtitle, "[KO] Coffee from Bintan")
        names = next(b[1] for b in PARTS["journey"]["blocks"] if b[0] == "text")
        data = self.values(SiteText.objects.get(language="en"), names)
        data["journey_title"] = "From Our Farm to Your Cup"
        self.post("journey", "text", data)
        self.assertEqual(SiteText.objects.get(language="zh").journey_title, "[ZH-HANS] From Our Farm to Your Cup")

    def test_editor_hand_edit_is_marked_and_kept(self):
        from .translate import hand_edited
        product = Product.objects.get(language="id", order=2)
        data = self.values(product, LIST["products"]["fields"])
        data["name"] = "Kopi Sangit Hitam Pekat"
        self.post("products", f"item:products:{product.pk}", data, lang="id")
        self.assertEqual(hand_edited(product), {"name"})
        self.assertEqual(self.deepl.requests, [])

    def test_editor_delete_forgets_marks(self):
        from .models import HandTranslation
        from .translate import mark_hand_edited
        product = Product.objects.get(language="id", order=2)
        mark_hand_edited(product, ["name"])
        self.post("products", f"item:products:{product.pk}", {"action": "delete"}, lang="id")
        self.assertEqual(HandTranslation.objects.count(), 0)
