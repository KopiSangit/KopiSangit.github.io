import ipaddress
from datetime import timedelta

from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import LoginFailure

MAX_FAILURES = 5
LOCK_MINUTES = 15


def _key(username):
    return (username or "").strip().lower()


def client_ip(request):
    if request is None:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    ip = forwarded.split(",")[0].strip() if forwarded else request.META.get("REMOTE_ADDR", "")
    try:
        return str(ipaddress.ip_address(ip))
    except ValueError:
        return None


def is_locked(username):
    since = timezone.now() - timedelta(minutes=LOCK_MINUTES)
    return LoginFailure.objects.filter(username=_key(username), created__gte=since).count() >= MAX_FAILURES


def record_failure(username, request):
    LoginFailure.objects.filter(created__lt=timezone.now() - timedelta(days=30)).delete()
    LoginFailure.objects.create(username=_key(username), ip=client_ip(request))


def clear_failures(username):
    LoginFailure.objects.filter(username=_key(username)).delete()


class LockoutLoginForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Wrong username or password.",
        "locked": f"Too many wrong tries. This login is locked for {LOCK_MINUTES} minutes.",
    }

    def clean(self):
        username = self.cleaned_data.get("username")
        if username and is_locked(username):
            raise ValidationError(self.error_messages["locked"], code="locked")
        try:
            cleaned = super().clean()
        except ValidationError:
            if username:
                record_failure(username, self.request)
            raise
        clear_failures(username)
        return cleaned
