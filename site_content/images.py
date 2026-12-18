from io import BytesIO
from pathlib import PurePosixPath

from PIL import Image, ImageOps

WEBP_QUALITY = 80
MAX_HEIGHT_RATIO = 1.5
MAX_UPLOAD_MB = 20
MAX_MEGAPIXELS = 50
MAX_JPEG_MEGAPIXELS = 250

Image.MAX_IMAGE_PIXELS = None


def too_many_pixels(fileobj):
    if hasattr(fileobj, "seek"):
        fileobj.seek(0)
    try:
        with Image.open(fileobj) as im:
            width, height = im.size
            limit = MAX_JPEG_MEGAPIXELS if im.format == "JPEG" else MAX_MEGAPIXELS
    except Exception:
        return None
    finally:
        if hasattr(fileobj, "seek"):
            fileobj.seek(0)
    if width * height > limit * 1_000_000:
        return (
            f"This photo is {width:,} × {height:,} pixels, too large to process. "
            f"Please shrink it to under {limit} megapixels (for example {round((limit * 1_000_000) ** 0.5):,} × "
            f"{round((limit * 1_000_000) ** 0.5):,}) and upload it again."
        )
    return None


def webp_name(name):
    return str(PurePosixPath(name).with_suffix(".webp"))


def to_webp(fileobj, max_width):
    if hasattr(fileobj, "seek"):
        fileobj.seek(0)
    max_height = round(max_width * MAX_HEIGHT_RATIO)
    with Image.open(fileobj) as im:
        im.draft(None, (max_height, max_height))
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "RGBA"):
            has_alpha = "A" in im.mode or "transparency" in im.info
            im = im.convert("RGBA" if has_alpha else "RGB")
        im.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        out = BytesIO()
        im.save(out, "WEBP", quality=WEBP_QUALITY, method=6)
    return out.getvalue()

