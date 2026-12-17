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
