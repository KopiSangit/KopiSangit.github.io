from django.conf import settings
from django.urls import reverse

from .sections import NAV


def dashboard_nav(request):
    """Sidebar links for the dashboard pages (only computed under /dashboard/)."""
    if not request.path.startswith("/dashboard/"):
        return {}
    items = []
    for label, name, kwargs in NAV:
        url = reverse(name, kwargs=kwargs)
        active = request.path == url if name == "dashboard:home" else request.path.startswith(url)
        items.append({"label": label, "url": url, "active": active})
    return {"dashboard_nav": items, "site_languages": settings.SITE_LANGUAGES}
