"""
Render the one-page site to plain HTML files for GitHub Pages.

    python manage.py build_static            # -> dist/
    python manage.py build_static --out docs

Output:
    dist/index.html          default language (English)
    dist/id/index.html       Indonesian
    dist/static/...          CSS + JS
    dist/media/...           images (only when media is stored locally)
    dist/.nojekyll           tells GitHub Pages to serve the files as they are
    dist/CNAME               only if CUSTOM_DOMAIN is set
"""
import os
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.template.loader import render_to_string
from django.test import RequestFactory

from site_content.content import build_context, page_path


class Command(BaseCommand):
    help = "Build the public site as static HTML (for GitHub Pages)."

    def add_arguments(self, parser):
        parser.add_argument("--out", default=str(settings.STATIC_BUILD_DIR), help="Output folder (default: dist)")

    def handle(self, *args, out, **options):
        out = Path(out)
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)

        request = RequestFactory().get("/")
        for code, _label in settings.SITE_LANGUAGES:
            sub = page_path(code)
            root = "../" * sub.count("/")
            html = render_to_string("site/home.html", build_context(code, root), request=request)
            target = out / sub / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(html, encoding="utf-8")
            self.stdout.write(f"  {target}")

        for folder in settings.STATICFILES_DIRS:
            shutil.copytree(folder, out / "static", dirs_exist_ok=True)
        if Path(settings.MEDIA_ROOT).exists():
            shutil.copytree(settings.MEDIA_ROOT, out / "media", dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns(".gitkeep", "*.txt"))

        (out / ".nojekyll").write_text("", encoding="utf-8")
        domain = os.environ.get("CUSTOM_DOMAIN", "").strip()
        if domain:
            (out / "CNAME").write_text(domain + "\n", encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Static site built in {out}/"))
