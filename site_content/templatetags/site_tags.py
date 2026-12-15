from django import template

register = template.Library()


@register.filter
def rupiah(value, language="en"):
    if value in (None, ""):
        return ""
    amount = f"{int(value):,}"
    if language == "id":
        amount = amount.replace(",", ".")
    return f"Rp{amount}"


@register.filter
def with_grams(wording, grams):
    return wording.replace("{grams}", str(grams))


@register.simple_tag(takes_context=True)
def asset(context, path):
    return f"{context.get('root', '')}static/{path}"


@register.simple_tag(takes_context=True)
def media(context, file_field, fallback=""):
    if hasattr(file_field, "name"):
        name = file_field.name or fallback
        if file_field.name and not context.get("static_build"):
            try:
                url = file_field.url
            except ValueError:
                url = ""
            if url.startswith(("http://", "https://")):
                return url
    else:
        name = file_field or fallback
    if not name:
        return ""
    if name.startswith(("http://", "https://")):
        return name
    return f"{context.get('root', '')}media/{name}"

