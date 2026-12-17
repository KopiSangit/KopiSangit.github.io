from functools import wraps

from django.conf import settings
from django.shortcuts import redirect


def can_use_dashboard(user):
    return user.is_active and user.is_staff


def public_url(path):
    site = settings.SITE_URL.rstrip("/")
    return site + path if site else None


def to_main_site(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if settings.PUBLIC_PAGES_REDIRECT and not getattr(request, "preview", False):
            return redirect(public_url(request.get_full_path()) or "dashboard:home")
        return view(request, *args, **kwargs)
    return wrapper


class NoIndexMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response
