import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from django.core.management import call_command
from django.db.models import Max

from site_content.models import PublishLog

from .sections import ALL_MODELS

log = logging.getLogger(__name__)

PUBLISHED = "Publishing has started. Your changes will be on the website in about 2 minutes."
NOT_PUBLISHED = ("Publishing didn't start. Please try again in a few minutes. "
                 "If it still doesn't work, tell the website team.")
BUILT_HERE = "The website was rebuilt on this computer (test copy). The live website has not changed."


def github_configured():
    return bool(settings.GITHUB_REPO and settings.GITHUB_DISPATCH_TOKEN)


def last_content_change():
    times = [m.objects.aggregate(t=Max("updated_at"))["t"] for m in ALL_MODELS]
    times = [t for t in times if t]
    return max(times) if times else None


def last_publish():
    return PublishLog.objects.filter(ok=True).first()


def has_unpublished_changes():
    changed, published = last_content_change(), last_publish()
    return bool(changed and (not published or changed > published.created_at))


def dispatch_to_github():
    url = f"https://api.github.com/repos/{settings.GITHUB_REPO}/dispatches"
    body = json.dumps({"event_type": settings.GITHUB_DISPATCH_EVENT}).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {settings.GITHUB_DISPATCH_TOKEN}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "kopi-sangit-dashboard",
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            ok = resp.status == 204
            return ok, ("GitHub is rebuilding the site. It is usually live within 1-2 minutes."
                        if ok else f"GitHub answered {resp.status}.")
    except urllib.error.HTTPError as e:
        return False, f"GitHub refused the request ({e.code}). Check GITHUB_REPO and the token's permissions."
    except urllib.error.URLError as e:
        return False, f"Could not reach GitHub: {e.reason}"


def publish_locally():
    call_command("export_content", verbosity=0)
    call_command("build_static", verbosity=0)
    return True, ("Saved content/content.json and built the site into dist/. "
                  "Commit and push to GitHub to put it live.")


def publish(user=""):
    github = github_configured()
    ok, detail = dispatch_to_github() if github else publish_locally()
    PublishLog.objects.create(user=str(user), ok=ok, message=detail)
    if not ok:
        log.warning("Publish failed: %s", detail)
    return ok, (PUBLISHED if github else BUILT_HERE) if ok else NOT_PUBLISHED

