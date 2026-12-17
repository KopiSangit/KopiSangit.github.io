from django import template

register = template.Library()


@register.filter
def file_url(value):
    if not getattr(value, "name", None):
        return ""
    try:
        return value.url
    except (AttributeError, ValueError):
        return ""


@register.filter
def file_noun(accept):
    if "image" in accept:
        return "photo"
    if "video" in accept or ".mp4" in accept:
        return "video"
    return "file"
