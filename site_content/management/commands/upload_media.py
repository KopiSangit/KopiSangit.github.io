from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.files.storage import FileSystemStorage, default_storage
from django.core.management.base import BaseCommand

SKIP = {".gitkeep"}


class Command(BaseCommand):
    help = "Upload media/ files that are missing from cloud storage."

    def handle(self, *args, **options):
        if isinstance(default_storage, FileSystemStorage):
            self.stdout.write("Photos are kept in the media/ folder, so there is nothing to upload.")
            return
        root = Path(settings.MEDIA_ROOT)
        uploaded = skipped = 0
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            if path.name in SKIP or path.suffix == ".txt":
                continue
            name = path.relative_to(root).as_posix()
            if default_storage.exists(name):
                skipped += 1
                continue
            with path.open("rb") as f:
                default_storage.save(name, File(f))
            uploaded += 1
            self.stdout.write(f"  uploaded {name}")
        self.stdout.write(self.style.SUCCESS(f"Photos: {uploaded} uploaded, {skipped} already in storage."))

