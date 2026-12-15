from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.tokens import default_token_generator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.views.decorators.http import require_POST

from .lockout import LOCK_MINUTES, clear_failures, is_locked

admin_required = user_passes_test(lambda u: u.is_active and u.is_superuser, login_url="dashboard:login")


class NewLoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField(required=False)

    def clean_username(self):
        name = self.cleaned_data["username"].strip()
        if get_user_model().objects.filter(username__iexact=name).exists():
            raise forms.ValidationError("That username is already taken.")
        return name


def set_password_link(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    return request.build_absolute_uri(reverse("dashboard:set_password", args=[uid, token]))


@admin_required
def logins(request):
    form = NewLoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = get_user_model().objects.create_user(
            form.cleaned_data["username"], email=form.cleaned_data["email"], is_staff=True)
        user.set_unusable_password()
        user.save()
        return render(request, "dashboard/login_link.html", {"person": user, "link": set_password_link(request, user)})
    users = list(get_user_model().objects.order_by("-is_superuser", "username"))
    for person in users:
        person.locked = is_locked(person.username)
    return render(request, "dashboard/logins.html", {"form": form, "users": users, "lock_minutes": LOCK_MINUTES})


@admin_required
@require_POST
def login_link(request, pk):
    user = get_object_or_404(get_user_model(), pk=pk, is_superuser=False)
    return render(request, "dashboard/login_link.html", {"person": user, "link": set_password_link(request, user)})


@admin_required
@require_POST
def login_remove(request, pk):
    user = get_object_or_404(get_user_model(), pk=pk, is_superuser=False)
    user.delete()
    messages.success(request, f"Removed the login {user.username}.")
    return redirect("dashboard:logins")


@admin_required
@require_POST
def login_unlock(request, pk):
    user = get_object_or_404(get_user_model(), pk=pk)
    clear_failures(user.username)
    messages.success(request, f"Unlocked the login {user.username}.")
    return redirect("dashboard:logins")
