from datetime import date
import shutil
from pathlib import Path

from django.conf import settings
from django.core.files.storage import FileSystemStorage, default_storage
from django.core.management.base import BaseCommand
from django.template.loader import render_to_string
from django.test import RequestFactory

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from site_content.content import ACTIVITIES_PAGE, PRODUCTS_PAGE, SHARE_IMAGE, build_context, page_path
from site_content.models import Hero

NOT_FOUND = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Page not found | Kopi Sangit</title>
<style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#2b1a10;color:#f5e9d6;font-family:system-ui,sans-serif;text-align:center;padding:24px}
h1{font-size:2.4rem;margin:0 0 12px}
p{margin:6px 0;opacity:.85}
a{display:inline-block;margin-top:20px;padding:12px 22px;background:#c8860d;color:#1a0f08;border-radius:4px;text-decoration:none;font-weight:600}
</style>
</head>
<body>
<main>
<h1>Kopi Sangit</h1>
<p>This page does not exist.</p>
<p>Halaman ini tidak ditemukan.</p>
<p>找不到此页面。</p>
<p>페이지를 찾을 수 없습니다.</p>
<a href="/">Home</a>
</main>
</body>
</html>
"""

HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()
"""

SHARE_SIZE = (1200, 630)
SHARE_LOGO = 380

PAGES = (("", "site/home.html"), (PRODUCTS_PAGE, "site/products.html"), (ACTIVITIES_PAGE, "site/activities.html"))


def storage_files(storage, path=""):
    dirs, files = storage.listdir(path)
    for name in files:
        yield f"{path}/{name}" if path else name
    for folder in dirs:
        yield from storage_files(storage, f"{path}/{folder}" if path else folder)


def logo_file(media_dir):
    for path in (media_dir / "logo.png", Path(settings.BASE_DIR) / "static" / "img" / "logo.png"):
        if path.exists():
            return path
    return None


def share_image(media_dir):
    hero = Hero.objects.exclude(image="").first()
    source = media_dir / hero.image.name if hero else None
    logo = logo_file(media_dir)
    if source and source.exists():
        with Image.open(source) as img:
            card = ImageOps.fit(img.convert("RGB"), SHARE_SIZE).filter(ImageFilter.GaussianBlur(6))
        card = ImageEnhance.Brightness(card).enhance(0.45)
    elif logo:
        card = Image.new("RGB", SHARE_SIZE, (43, 29, 20))
    else:
        return
    if logo:
        with Image.open(logo) as img:
            mark = img.convert("RGB").resize((SHARE_LOGO, SHARE_LOGO), Image.Resampling.LANCZOS)
        mask = mark.convert("L").point(lambda v: 0 if v < 38 else min(255, (v - 38) * 6))
        card.paste(mark, ((SHARE_SIZE[0] - SHARE_LOGO) // 2, (SHARE_SIZE[1] - SHARE_LOGO) // 2), mask)
    card.save(media_dir / SHARE_IMAGE, "JPEG", quality=85, optimize=True)


def site_icons(out, media_dir):
    logo = logo_file(media_dir)
    if not logo:
        return
    with Image.open(logo) as img:
        icon = img.convert("RGB")
        icon.save(out / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
        icon.resize((180, 180), Image.Resampling.LANCZOS).save(out / "apple-touch-icon.png")


def sitemap(site):
    today = date.today().isoformat()
    urls = []
    for page, _template in PAGES:
        group = [(code, f"{site}/{page_path(code)}{page}") for code, _label in settings.SITE_LANGUAGES]
        alternates = "".join(f'<xhtml:link rel="alternate" hreflang="{code}" href="{url}"/>' for code, url in group)
        urls += [f"<url><loc>{url}</loc><lastmod>{today}</lastmod>{alternates}</url>" for _code, url in group]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            f"{''.join(urls)}</urlset>\n")


class Command(BaseCommand):
    help = "Build the public site as static HTML (for Cloudflare Pages)."

    def add_arguments(self, parser):
        parser.add_argument("--out", default=str(settings.STATIC_BUILD_DIR), help="Output folder (default: dist)")

    def handle(self, *args, out, **options):
        out = Path(out)
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)

        request = RequestFactory().get("/")
        for code, _label in settings.SITE_LANGUAGES:
            for page, template in PAGES:
                sub = page_path(code) + page
                root = "../" * sub.count("/")
                context = build_context(code, root, page=page)
                context["static_build"] = True
                html = render_to_string(template, context, request=request)
                target = out / sub / "index.html"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(html, encoding="utf-8")
                self.stdout.write(f"  {target}")

        for folder in settings.STATICFILES_DIRS:
            shutil.copytree(folder, out / "static", dirs_exist_ok=True)
        if Path(settings.MEDIA_ROOT).exists():
            shutil.copytree(settings.MEDIA_ROOT, out / "media", dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns(".gitkeep", "*.txt"))
        if not isinstance(default_storage, FileSystemStorage):
            for name in storage_files(default_storage):
                target = out / "media" / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with default_storage.open(name, "rb") as source:
                    target.write_bytes(source.read())

        share_image(out / "media")
        site_icons(out, out / "media")
        site = settings.SITE_URL.rstrip("/")
        robots = "User-agent: *\nAllow: /\n"
        if site:
            robots += f"Sitemap: {site}/sitemap.xml\n"
            (out / "sitemap.xml").write_text(sitemap(site), encoding="utf-8")
        (out / "robots.txt").write_text(robots, encoding="utf-8")
        (out / "404.html").write_text(NOT_FOUND, encoding="utf-8")
        (out / "_headers").write_text(HEADERS, encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Static site built in {out}/"))

