from django.conf import settings
from django.urls import reverse

from .sections import NAV

ADMIN_ONLY = {"dashboard:logins"}


def dashboard_nav(request):
    if not request.path.startswith("/dashboard/"):
        return {}
    items = []
    for label, name, kwargs in NAV:
        if name in ADMIN_ONLY and not request.user.is_superuser:
            continue
        url = reverse(name, kwargs=kwargs)
        active = request.path == url if name == "dashboard:home" else request.path.startswith(url)
        items.append({"label": label, "url": url, "active": active})
    return {"dashboard_nav": items, "site_languages": settings.SITE_LANGUAGES,
            "live_site_url": settings.SITE_URL or reverse("dashboard:preview")}


def preview(request):
    return {"preview": getattr(request, "preview", False), "preview_edit": getattr(request, "preview_edit", None)}
