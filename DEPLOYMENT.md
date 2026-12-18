# Deployment status

Last checked: 15 Dec 2026. Hosted and maintained by Jason.

## What is live

| Part | Address | Runs on | Status |
|---|---|---|---|
| Public site | https://kopisangit.pages.dev | Cloudflare Pages, project `kopisangit` | Live |
| Dashboard (owner edits here) | https://kopisangit-dashboard.onrender.com/dashboard/ | Render, free web service, Singapore | Live |
| Dashboard preview (saved, not yet published) | https://kopisangit-dashboard.onrender.com/dashboard/preview/ | Same server, login needed. Every other address on this server goes to the live site | Live |
| Photos + database backup | `s3://kopisangit-site/` (`media/`, `db/`) | AWS S3, Singapore | Live |
| Build and deploy robot | `.github/workflows/deploy.yml` | GitHub Actions | Passing |
| Code | https://github.com/KopiSangit/KopiSangit.github.io | GitHub, KopiSangit organization | Public repo (the name is historical; GitHub Pages is off) |

## What is used, and why

| Service | Job | Why this one | Cost |
|---|---|---|---|
| Cloudflare Pages | Serves the built HTML, CSS, JS and photos | Free, unlimited bandwidth, global CDN, custom domain and analytics free | Free |
| GitHub Actions | Tests, builds and deploys on every push and every Publish | Built into GitHub, free for public repos | Free |
| Render | Runs the Django dashboard (Docker, gunicorn) | Free plan, deploys straight from GitHub | Free (sleeps after 15 min idle) |
| AWS S3 | Photos and the live database backup | Never pauses, costs cents for this size | Cents a month, US$1 budget alert set |
| Litestream | Copies the SQLite database to S3 within a second of each save, restores it on start | Keeps SQLite (no paid database server) | Free |
| Django + SQLite | The dashboard and the page templates | The team knows Django | Free |
| DeepL API Free | Translates the owner's English edits into ID, 中文 and 한국어 in the dashboard | Good quality in all four languages, called with Python's built-in tools (no extra package) | Free up to 500,000 characters a month |

Not used: Supabase (pauses quiet projects), AWS RDS (bills every hour, even when idle), cPanel (manual uploads).

## How it flows

**Owner edits and presses Publish**
1. The dashboard saves to SQLite on Render. Litestream copies the change to `s3://kopisangit-site/db/`.
2. Publish sends a `repository_dispatch` to GitHub with `GITHUB_DISPATCH_TOKEN`.
3. GitHub Actions: run the tests → restore the database from S3 → build the static site (photos copied from S3) → back up the content to `content/content.json` and `media/` on `main` → deploy to Cloudflare Pages.
4. The live site updates in about 1–2 minutes.

**Owner saves an English page**
1. Prices, pack sizes, photos and "Show on site" are copied to the same item in every language.
2. The text fields she changed are sent to DeepL with `DEEPL_API_KEY` and saved in ID, 中文 and 한국어, before Publish runs.
3. Fields corrected by hand in another language are left alone and listed in the save message. "Translate from English" under a block in Edit website (in that language) replaces them on purpose.
4. If DeepL can't be reached or the key is missing, the English is still saved and a warning says what wasn't translated.

**A developer pushes to `main`**
- GitHub Actions runs the same steps as above.
- Render rebuilds the Docker image and restarts the dashboard. Commits that only change `content/` or `media/` are skipped (`buildFilter` in `render.yaml`).

**Render restarts (deploy, crash, wake from sleep)**
- `scripts/start-dashboard.sh`: restore the database from S3 → migrate → create the admin login if it's missing → upload missing photos → start gunicorn under Litestream.

## Logins

| Role | Who | Can |
|---|---|---|
| Admin | Jason (`admin`) | Everything, plus the Logins page |
| Editor | The owner | Edit content and Publish |

After 5 wrong passwords a login locks for 15 minutes; an admin can unlock it at once on the Logins page. Photos are converted to WebP and resized on upload (1920 px for full-width photos, 800 px for cards); files over 20 MB are refused.

Admins add editors on the Logins page. The editor gets a one-time link (valid 7 days) to choose their own password. `DJANGO_SUPERUSER_*` in Render only creates the admin login if it's missing.

## Secrets (never in code)

| Where | Secret | IAM user / scope |
|---|---|---|
| GitHub → Settings → Secrets → Actions | `MEDIA_S3_BUCKET`, `MEDIA_S3_REGION`, `MEDIA_S3_ACCESS_KEY`, `MEDIA_S3_SECRET_KEY` | `kopisangit-build`: read only |
| Render → Environment | `MEDIA_S3_*`, `DJANGO_SECRET_KEY`, `GITHUB_DISPATCH_TOKEN`, `DJANGO_SUPERUSER_*` | `kopisangit-dashboard`: read, write, delete |
| GitHub → Settings → Secrets → Actions | `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | Token `kopisangit-github-deploy`: Cloudflare Pages Edit only |
| GitHub token | Fine-grained, KopiSangit org, Contents read/write | Expires Dec 2027 |
| Render → Environment | `DEEPL_API_KEY` | DeepL API Free key (ends in `:fx`), translation only. Not needed by GitHub Actions |

## Automatic translation (DeepL)

1. Create a DeepL API Free account and copy the key from Account → API Keys.
2. Render → `kopisangit-dashboard` → Environment → add `DEEPL_API_KEY` → Save. Render restarts the dashboard.
3. Check: edit a product's description in English and save. The message should say "Translated into ID, 中文, 한국어."

Locally, put the key in `.env`. Tests never use it. If the key leaks, delete it in the DeepL account and make a new one. DeepL's usage page shows how much of the monthly allowance is used; when it runs out, saving still works and a warning says so.

## S3 bucket settings

Private (Block all public access on), versioning on, SSE-S3 encryption, lifecycle rule `expire-old-versions`: old versions deleted after 30 days, unfinished uploads after 7 days.

## Traffic tracking (ready, off)

The public pages load GoatCounter when `GOATCOUNTER_CODE` is set in `kopisangit/settings.py` (or the build environment). QR codes carry `?ref=qr-…` so QR visits show separately from normal visits:

| QR | Link |
|---|---|
| Tables | `https://kopisangit.pages.dev/?ref=qr-table` |
| Stage signs | `https://kopisangit.pages.dev/?ref=qr-<link name>#<link name>`, e.g. `?ref=qr-coffee-bushes#coffee-bushes`. Dashboard > Edit website > Farm to cup lists each one. Signs already printed with `?ref=qr-stage-1#stage-1` … `#stage-4` keep working. |

## Cloudflare Pages

Every build deploys `dist/` to the Cloudflare Pages project `kopisangit` with `cloudflare/wrangler-action`. The build also writes `404.html` (a real "not found" page, so unknown links don't show the home page) and `_headers` (basic security headers). GitHub Pages is switched off.

A custom domain (e.g. `www.kopisangitbintan.com`) is added in Cloudflare → Workers & Pages → `kopisangit` → Custom domains. Then change `SITE_URL` in GitHub variables and in Render to the new address.

## Search engines and sharing

The repository variable `SITE_URL` (and Render's `SITE_URL`) must be the public address, now `https://kopisangit.pages.dev`. The build then adds `sitemap.xml` (every page in every language), a `robots.txt` that points to it, canonical and language links, and preview tags for WhatsApp, Facebook and X with `media/share.jpg` (1200×630, made from the hero photo). The variable `GOOGLE_SITE_VERIFICATION` adds Google Search Console's verification tag. `GOATCOUNTER_CODE` turns on visit counting.

## Known limits

- One writer at a time: don't edit in the dashboard while Render is deploying.
- Render free sleeps after 15 minutes. The first visit afterwards takes about a minute.
- If the bucket is ever lost, the fallback is `content/content.json` + `media/` from the last Publish.
- Items are matched across languages by their position. Moving an item up or down in only one language pairs the wrong items for syncing and translation.
- Journey stage cards are not translated; they are added in each language separately.
- The "corrected by hand" marks live only in the dashboard database, not in `content/content.json`.

## Local development

See `README.md`. Leave `MEDIA_S3_*` empty in `.env`: the laptop uses `db.sqlite3` and the `media/` folder.
