from functools import wraps

from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def can_use_dashboard(user):
    return user.is_active and user.is_staff


def public_url(request):
    site = settings.SITE_URL.rstrip("/")
    if not site:
        return None
    return site + request.get_full_path()


def staff_preview(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if settings.PUBLIC_PAGES_STAFF_ONLY:
            if not can_use_dashboard(request.user):
                url = public_url(request)
                if url:
                    return redirect(url)
                return redirect_to_login(request.get_full_path(), settings.LOGIN_URL)
            request.preview = True
        return view(request, *args, **kwargs)
    return wrapper


class NoIndexMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response
