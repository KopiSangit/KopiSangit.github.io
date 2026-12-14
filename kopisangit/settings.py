"""
Django settings for the Kopi Sangit site.

Secrets and contact details are read from the .env file in the project root
(copy .env.example to .env). Nothing secret is written in this file.
"""
import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env(name, default=""):
    """Read a setting from the environment; an empty value counts as not set."""
    return os.environ.get(name) or default


def env_bool(name, default=False):
    return env(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-only-insecure-key-change-me")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in env("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "site_content",
    "dashboard",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "kopisangit.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "dashboard.context_processors.dashboard_nav",
            ],
        },
    },
]

WSGI_APPLICATION = "kopisangit.wsgi.application"

# SQLite by default. Set DATABASE_URL (e.g. a Supabase / Postgres URL) to use a hosted database.
DATABASES = {
    "default": dj_database_url.parse(
        env("DATABASE_URL", f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
        conn_max_age=600,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Jakarta"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}

# Hosted mode: keep uploaded images in S3-compatible cloud storage (e.g. Supabase
# Storage or AWS S3) instead of the media/ folder. Only used when MEDIA_S3_BUCKET is set.
if env("MEDIA_S3_BUCKET"):
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": env("MEDIA_S3_BUCKET"),
            "endpoint_url": env("MEDIA_S3_ENDPOINT") or None,
            "region_name": env("MEDIA_S3_REGION") or None,
            "access_key": env("MEDIA_S3_ACCESS_KEY"),
            "secret_key": env("MEDIA_S3_SECRET_KEY"),
            "custom_domain": env("MEDIA_PUBLIC_DOMAIN") or None,  # public URL host + path, no https://
            "querystring_auth": False,
            "file_overwrite": False,
        },
    }

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "dashboard:login"
LOGIN_REDIRECT_URL = "dashboard:home"
LOGOUT_REDIRECT_URL = "dashboard:login"

# ---------------------------------------------------------------------------
# Site languages: (code, label). The first one is the default page (index.html);
# the others are built to <code>/index.html.
# ---------------------------------------------------------------------------
SITE_LANGUAGES = [("en", "EN"), ("id", "ID")]

# ---------------------------------------------------------------------------
# Contact and location details (from .env) shown on the public page.
# ---------------------------------------------------------------------------
CONTACT = {
    "whatsapp_number": env("WHATSAPP_NUMBER", "6287876843686"),
    "whatsapp_display": env("WHATSAPP_DISPLAY", "+62 878-7684-3686"),
    "email": env("CONTACT_EMAIL", "hello@kopisangit.com"),
    "instagram_handle": env("INSTAGRAM_HANDLE", "kopisangitbintan"),
    "location_name": env("LOCATION_NAME", "Kopi Sangit Bawah Langit"),
    "location_address": env("LOCATION_ADDRESS", "Bintan, Kepulauan Riau, Indonesia"),
    # The farm's Google Maps listing: "Coffee Plantation 'Kopi Sangit Bawah Langit'
    # & Kampung Kelulut", Kp. Bangun Rejo, Kota Baru, Teluk Sebong, Bintan.
    # Place ID ChIJ0c8lXyx52TERapXhX5FwYcw (the same listing as CID 14727176026159420778).
    "maps_link": env("LOCATION_MAPS_LINK", "https://www.google.com/maps?cid=14727176026159420778"),
    "maps_embed_url": env("LOCATION_MAPS_EMBED_URL", "https://maps.google.com/maps?cid=14727176026159420778&output=embed"),
    "google_review_url": env(
        "GOOGLE_REVIEW_URL", "https://search.google.com/local/writereview?placeid=ChIJ0c8lXyx52TERapXhX5FwYcw"),
}

# ---------------------------------------------------------------------------
# Publishing: where the static build goes and how the admin "Publish" button
# asks GitHub Actions to rebuild the live site.
# ---------------------------------------------------------------------------
STATIC_BUILD_DIR = BASE_DIR / env("STATIC_BUILD_DIR", "dist")
SITE_URL = env("SITE_URL", "")
GITHUB_REPO = env("GITHUB_REPO", "")  # e.g. "your-name/kopi-sangit-site"
GITHUB_DISPATCH_TOKEN = env("GITHUB_DISPATCH_TOKEN", "")
GITHUB_DISPATCH_EVENT = env("GITHUB_DISPATCH_EVENT", "content-updated")
AUTO_PUBLISH = env_bool("AUTO_PUBLISH", False)
