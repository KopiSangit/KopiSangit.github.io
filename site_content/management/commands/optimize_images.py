"""
Convert photos stored before automatic WebP conversion existed (F8).

    python manage.py optimize_images                    # convert, keep the old files
    python manage.py optimize_images --delete-originals # also delete old files nothing uses

For every record with a photo that is not WebP yet, it writes a shrunk .webp
next to the original and points the record at it. Records in different
languages that share one photo end up sharing the one .webp. Safe to run again:
records that already point at a .webp are skipped.

Afterwards run `python manage.py export_content` so content/content.json
(what the GitHub build loads) uses the new file names.
"""
from django.apps import apps
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.db import models

from site_content.images import to_webp, webp_name


def image_models():
    for model in apps.get_app_config("site_content").get_models():
        fields = [f.name for f in model._meta.fields if isinstance(f, models.ImageField)]
        if fields:
            yield model, fields


class Command(BaseCommand):
    help = "Convert stored photos to resized WebP and point the content at them."

    def add_arguments(self, parser):
        parser.add_argument("--delete-originals", action="store_true",
                            help="Delete the old files once no record uses them.")

    def handle(self, *args, delete_originals=False, **options):
        storage = default_storage
        replaced = set()
        for model, fields in image_models():
            for obj in model.objects.all():
                for name in fields:
                    old = getattr(obj, name).name
                    if not old or old.lower().endswith(".webp"):
                        continue
                    if not storage.exists(old):
                        self.stderr.write(f"  missing file, skipped: {old}")
                        continue
                    new = webp_name(old)
                    if not storage.exists(new):
                        with storage.open(old, "rb") as f:
                            data = to_webp(f, model.image_max_width)
                        new = storage.save(new, ContentFile(data))
                        self.stdout.write(f"  {old} ({storage.size(old) // 1024} KB) -> "
                                          f"{new} ({len(data) // 1024} KB)")
                    # .update() so the timestamp and other fields stay as they are
                    model.objects.filter(pk=obj.pk).update(**{name: new})
                    replaced.add(old)

        if delete_originals:
            in_use = {getattr(obj, name).name for model, fields in image_models()
                      for obj in model.objects.all() for name in fields}
            for old in sorted(replaced - in_use):
                storage.delete(old)
                self.stdout.write(f"  deleted {old}")

        self.stdout.write(self.style.SUCCESS(
            f"Converted {len(replaced)} photo(s). Run `python manage.py export_content` to update content/content.json."))
