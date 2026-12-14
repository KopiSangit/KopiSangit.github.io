"""
Photo shrinking (F8: page weight).

Every photo is stored as WebP, no wider than it is ever shown on the page
(see `image_max_width` on each model). Uploads from the dashboard are converted
when the record is saved; `python manage.py optimize_images` converts photos
that were stored before this existed.
"""
from io import BytesIO
from pathlib import PurePosixPath

from PIL import Image, ImageOps

WEBP_QUALITY = 80


def webp_name(name):
    """'products/dark.jpg' -> 'products/dark.webp'."""
    return str(PurePosixPath(name).with_suffix(".webp"))


def to_webp(fileobj, max_width):
    """Read an image (path or file object) and return it as WebP bytes,
    scaled down to `max_width` pixels wide (never scaled up)."""
    if hasattr(fileobj, "seek"):
        fileobj.seek(0)
    with Image.open(fileobj) as im:
        im = ImageOps.exif_transpose(im)  # phone photos: apply the rotation flag
        if im.mode not in ("RGB", "RGBA"):
            has_alpha = "A" in im.mode or "transparency" in im.info
            im = im.convert("RGBA" if has_alpha else "RGB")
        if im.width > max_width:
            im = im.resize((max_width, round(im.height * max_width / im.width)), Image.Resampling.LANCZOS)
        out = BytesIO()
        im.save(out, "WEBP", quality=WEBP_QUALITY, method=6)
    return out.getvalue()
