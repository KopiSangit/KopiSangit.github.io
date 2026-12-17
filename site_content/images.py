from io import BytesIO
from pathlib import PurePosixPath

from PIL import Image, ImageOps

WEBP_QUALITY = 80
MAX_HEIGHT_RATIO = 1.5
MAX_UPLOAD_MB = 20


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

