from io import BytesIO
from pathlib import PurePosixPath

from PIL import Image, ImageOps

WEBP_QUALITY = 80


def webp_name(name):
    return str(PurePosixPath(name).with_suffix(".webp"))


def to_webp(fileobj, max_width):
    if hasattr(fileobj, "seek"):
        fileobj.seek(0)
    with Image.open(fileobj) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "RGBA"):
            has_alpha = "A" in im.mode or "transparency" in im.info
            im = im.convert("RGBA" if has_alpha else "RGB")
        if im.width > max_width:
            im = im.resize((max_width, round(im.height * max_width / im.width)), Image.Resampling.LANCZOS)
        out = BytesIO()
        im.save(out, "WEBP", quality=WEBP_QUALITY, method=6)
    return out.getvalue()

