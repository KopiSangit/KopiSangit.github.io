# Hosting on GitHub Pages with automatic updates

## Short answer

**Yes, it works, with one catch.** GitHub Pages only serves static files (HTML, CSS, JS, images). It cannot run Python, so Django itself cannot live there. Two things follow from that:

1. **The customer page goes on GitHub Pages.** Django renders the page into plain HTML (`python manage.py build_static`), and GitHub Actions builds and deploys it. That's already set up in `.github/workflows/deploy.yml`.
2. **The admin dashboard has to run somewhere else.** It can run either on a laptop (free, simplest) or on a small hosted server (so the owner can edit from her phone). Pressing **Publish** in the dashboard starts the GitHub Actions rebuild, and the live page updates about 1–2 minutes later.

```
  Dashboard (Django)                  GitHub                         Visitors
 ┌────────────────────┐   Publish   ┌──────────────────────────┐   ┌──────────────┐
 │ edit text / photos │ ──────────▶ │ Actions: build_static     │ ─▶│ GitHub Pages │
 │ (laptop or hosted) │             │ → deploy to Pages         │   │ (static HTML)│
 └────────────────────┘             └──────────────────────────┘   └──────────────┘
```

## Option A: "Laptop admin" (free, works today)

The dashboard runs on a teammate's laptop. The content travels to GitHub inside the repo.

1. Edit in `/dashboard/`, then press **Publish**. This writes `content/content.json` and builds `dist/` locally so you can check it.
2. Commit and push (`git add . && git commit -m "content" && git push`, or use GitHub Desktop).
3. The push starts the workflow, which loads `content/content.json`, builds the site and deploys it.

Good for: the Bintan programme, a student team, handing over a finished site.
Limit: the owner can't edit it herself unless Django runs on her machine. This is the same limit the cPanel site had in practice.

## Option B: "Hosted admin" (owner edits from anywhere, still $0 on free tiers)

| Piece | Free choice | Why |
|---|---|---|
| Dashboard (Django) | **Render** free web service | Deploys straight from GitHub; runs `gunicorn kopisangit.wsgi` |
| Database | **Supabase** Postgres (`DATABASE_URL`) | Render's disk is wiped on every restart, so SQLite can't be used there |
| Photos | **Supabase Storage** via its S3 API (`MEDIA_S3_*`) | Same reason; the built page links to the photos there |
| Public site | **GitHub Pages** | Unchanged |
| Publish → rebuild | GitHub `repository_dispatch` (`GITHUB_REPO` + `GITHUB_DISPATCH_TOKEN`) | Already in `dashboard/publish.py` |

Free-tier trade-offs:
- **Render free** puts the dashboard to sleep after 15 minutes without visits, and the next visit takes about a minute to wake it. That's fine for an admin page, but tell the owner to expect it. Render's Starter plan (about US$7/month) removes the sleep.
- **Supabase free** pauses the project after a week with too little activity. The workflow's weekly scheduled run reads the database, which should keep it active. That isn't guaranteed, and a paused project can be resumed from the Supabase dashboard.
- Supabase free also caps the database at 500 MB and file storage at 1 GB, which is far more than this site needs.

Setup outline:
1. Supabase: create a project, copy the Postgres connection string (Session pooler) and create a **public** storage bucket, e.g. `media`. Under Storage > S3, create access keys.
2. Render: New > Web Service > this repo.
   - Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - Start command: `gunicorn kopisangit.wsgi`
   - Environment: the `.env` values plus `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS=<app>.onrender.com`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://<app>.onrender.com`, `DATABASE_URL`, `MEDIA_S3_*` and `MEDIA_PUBLIC_DOMAIN`.
3. Run `python manage.py seed_content` and `createsuperuser` once (Render shell), then edit the contact details in the dashboard and upload the photos from `media/` again so they land in the storage bucket.
4. GitHub: create a fine-grained token limited to this repo with **Contents: Read and write**, and put it in Render as `GITHUB_DISPATCH_TOKEN` along with `GITHUB_REPO=owner/repo`. In the repo's Actions **Secrets**, add `DATABASE_URL` and the `MEDIA_S3_*` keys so the build can read the content.

Note: the hosted mode (Postgres + S3 storage + dispatch) has only been tested here in pieces: settings load, and the dispatch call matches GitHub's API. Do a full test run on Render/Supabase before handing it to the owner.

## Option C: "AWS mode" (what we use; nothing pauses, costs cents)

Supabase's free tier pauses a project after a quiet week, and the owner edits rarely, so the photos and the database both live in **one private S3 bucket** instead:

| Piece | Where | Notes |
|---|---|---|
| Photos | `s3://kopisangit-site/media/` | django-storages (`MEDIA_S3_*`) |
| Database | `s3://kopisangit-site/db/` | Litestream copies the SQLite file there within a second of every save |
| Dashboard | Render free web service (Docker, Singapore) | `Dockerfile` + `render.yaml` |
| Public site | GitHub Pages | The build restores the database and copies the photos into `dist/` |

How it fits together:
- **Render start** (`scripts/start-dashboard.sh`): restore the database from S3 → migrate → on the very first start, load `content/content.json` and create the admin login from `DJANGO_SUPERUSER_*` → upload any photo from `media/` that's missing in S3 → start gunicorn under `litestream replicate`.
- **GitHub Actions** (`scripts/load-content.sh`): restore the same database from S3 (read-only keys), build, deploy. If the dashboard has never run, it falls back to `content/content.json`.
- **Content backup in the repo:** after each build from S3, the robot exports the database to `content/content.json`, copies new photos into `media/` and commits both to `main` (`scripts/save-content.sh`). The fallback is never more than one Publish behind. Render ignores these commits (`buildFilter` in `render.yaml`), so a Publish never restarts the dashboard. Run `git pull` before you start work.
- **The bucket stays private.** Visitors never load anything from S3: the build copies the photos into the site. The dashboard shows them with short-lived signed links.

IAM users (each limited to this bucket):
- `kopisangit-dashboard` (Render): `ListBucket`, `GetBucketLocation`, `GetObject`, `PutObject`, `DeleteObject`
- `kopisangit-build` (GitHub Actions): `ListBucket`, `GetBucketLocation`, `GetObject`

Setup:
1. AWS: create an access key for each IAM user (use case "Application running outside AWS").
2. Render: New > Blueprint > this repo. It reads `render.yaml`. Fill in the `sync: false` values: the dashboard user's keys, `DJANGO_ALLOWED_HOSTS=<app>.onrender.com`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://<app>.onrender.com`, the owner's login, `GITHUB_DISPATCH_TOKEN`, `SITE_URL`.
3. GitHub: Settings > Secrets and variables > Actions > Secrets: `MEDIA_S3_BUCKET=kopisangit-site`, `MEDIA_S3_REGION=ap-southeast-1`, and the **build** user's keys as `MEDIA_S3_ACCESS_KEY` / `MEDIA_S3_SECRET_KEY`.
4. Open the dashboard, change something, press Publish, and watch the Actions run.

Known limits:
- **Fallback photos:** if the bucket is ever lost, the photos in `media/` are the ones from the last backup commit.
- **One writer at a time.** Litestream assumes one server writes the database. During a Render deploy the old and new copies overlap for a moment, so don't edit while a deploy is running.
- **Render free sleeps** after 15 minutes idle. Waking takes about a minute, plus a few seconds to restore the database.
- **Bucket versioning is on**, so Litestream's old backup pieces stay as old versions. Add a lifecycle rule ("Expire noncurrent versions after 30 days") to keep the bill at cents.
- AWS credits for this account expired on 4 Dec 2026, so usage is billed. A US$1 budget alert is set up.

## GitHub Pages setup (both options)

1. Create the repo and push this project.
2. Go to Settings > Pages > Source and choose **GitHub Actions**.
3. Under Settings > Secrets and variables > Actions > **Variables**, add `SITE_URL` and, for a custom domain, `CUSTOM_DOMAIN=www.kopisangitbintan.com`. Contact details come from `content/content.json` in local mode or the dashboard database in hosted mode.
4. For a custom domain, point the domain's DNS at GitHub Pages: a CNAME for `www` to `<user>.github.io`. It's currently pointed at the cPanel host, so this is the owner's or domain holder's call.

Things to know about GitHub Pages:
- **Private repos:** Pages is free for public repos. Private repos need GitHub Pro, which students get free through the GitHub Student Developer Pack, or Team.
- **Terms:** GitHub says Pages must not be used as free hosting for an online business or a site mainly for commercial transactions. A brochure page whose orders happen on WhatsApp is a grey area. If the owner wants it to be clearly allowed, the same `dist/` folder can be deployed to another static host instead (e.g. Cloudflare Pages or Netlify; check their current terms).
- **Limits:** 1 GB per published site and a soft 100 GB/month of bandwidth, which is plenty here.
