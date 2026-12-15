"""
Django settings for the Kopi Sangit site.

Secrets and settings are read from the .env file in the project root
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

# SQLite by default (the db.sqlite3 file). SQLITE_PATH moves the file, e.g. on the hosted
# dashboard, where Litestream backs it up to S3 (see litestream.yml and DEPLOYMENT.md).
# Set DATABASE_URL (a Postgres URL) to use a hosted database server instead.
SQLITE_PATH = Path(env("SQLITE_PATH", str(BASE_DIR / "db.sqlite3")))
DATABASES = {
    "default": dj_database_url.parse(
        env("DATABASE_URL", f"sqlite:///{SQLITE_PATH}"),
        conn_max_age=600,
    )
}
if DATABASES["default"]["ENGINE"] == "django.db.backends.sqlite3":
    # WAL mode is what Litestream needs; busy_timeout lets two requests wait for each other.
    DATABASES["default"].setdefault("OPTIONS", {})["init_command"] = (
        "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=5000;"
    )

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
            "location": env("MEDIA_S3_LOCATION", "media"),
            "querystring_auth": not env("MEDIA_PUBLIC_DOMAIN"),
            "signature_version": "s3v4",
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
SITE_LANGUAGES = [("en", "EN"), ("id", "ID"), ("zh", "中文"), ("ko", "한국어")]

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
