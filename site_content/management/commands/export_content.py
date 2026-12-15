"""
Save all site content to content/content.json (a Django fixture).

The GitHub Actions build loads this file when it has no DATABASE_URL, so in
"local mode" the content travels to GitHub with a normal commit + push:

    python manage.py export_content
    python manage.py loaddata content/content.json   # what the build does
"""
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand

MODELS = [
    "site_content.SiteText", "site_content.Hero", "site_content.About", "site_content.AboutFeature",
    "site_content.Product", "site_content.JourneyStep", "site_content.JourneyCard", "site_content.JourneyQuote",
    "site_content.Statistic", "site_content.QuizQuestion", "site_content.QuizResult", "site_content.ContactDetails",
]


class Command(BaseCommand):
    help = "Export site content to content/content.json."

    def add_arguments(self, parser):
        parser.add_argument("--out", default=str(Path(settings.BASE_DIR) / "content" / "content.json"))

    def handle(self, *args, out, **options):
        path = Path(out)
        path.parent.mkdir(parents=True, exist_ok=True)
        content = StringIO()
        call_command("dumpdata", *MODELS, indent=2, stdout=content, verbosity=0)
        path.write_text(content.getvalue(), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Content saved to {path}"))
