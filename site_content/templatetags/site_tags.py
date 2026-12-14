"""Template helpers that build RELATIVE links, so the static build works on
GitHub Pages both at a custom domain and under username.github.io/repo/."""
from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def asset(context, path):
    """{% asset 'css/site.css' %} -> 'static/css/site.css' (or '../static/...')."""
    return f"{context.get('root', '')}static/{path}"


@register.simple_tag(takes_context=True)
def media(context, file_field, fallback=""):
    """{% media hero.image 'hero/hero.jpg' %} -> 'media/hero/hero.jpg'.

    Works with an ImageField or a plain path. If the file lives in cloud storage
    (an absolute https URL), that URL is used as is."""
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
