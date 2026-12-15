# CLAUDE.md: working on the Kopi Sangit site

You are helping a 3-person student team improve the website of **Kopi Sangit Bawah Langit**, a coffee and stingless-bee (kelulut) farm in Bintan, Indonesia. The owner is a woman ("she/her"). She edits content in the dashboard; the team writes the code.

Read `README.md` (project layout, Laravel → Django map) and `WORKPLAN.md` (features F1–F11, who owns what) before the first change in a session.

## How to work with me (most important)

1. **Small steps.** Before coding, list the plan as 3–6 numbered steps. Then do **one step at a time**: make the change, show what changed and how to check it (command to run, URL to open, what to look for).
2. **Stop after each step** and wait for me to say "next" (or to ask for changes). Don't run ahead into the next step.
3. **Always end a step with a commit message suggestion**, following the convention below. I make the commits myself, a bit at a time. Don't run `git commit` or `git push` unless I ask.
4. If a step needs a database change, say so up front. Migrations need care (rules below).
5. If something in the request is unclear, or would conflict with another teammate's feature in `WORKPLAN.md`, ask before changing it.

## Commit convention (one line)

```
<type>(<scope>): <what changed, imperative, max ~60 chars>
```
- **type:** `feat` (new behaviour), `fix` (bug), `style` (CSS/visual only), `refactor`, `content` (text/photos/`content.json`), `docs`, `test`, `chore` (deps, config)
- **scope:** the feature number (`F1`…`F11`) or an area (`dashboard`, `build`, `ci`)
- Examples: `feat(F2): add price and pack size to Product` · `style(F7): stack journey cards as swipe row on mobile` · `fix(F11): put About title before eyebrow` · `content(F1): add 中文 hero text`

One commit = one logical change, and a migration file goes in the same commit as the model change that created it.

## Project facts

- **Stack:** Django 6.1 (Python 3.12+), plain HTML/CSS/JS (no front-end framework, no build step), SQLite locally.
- **Apps:** `site_content` (models, public page, management commands) and `dashboard` (owner's admin at `/dashboard/`).
- **Public page:** one page per language: `/` (en), `/id/`, and later `/zh/`, `/ko/`. Languages come from `SITE_LANGUAGES` in `kopisangit/settings.py`.
- **Data model:** every content model has a `language` field. "Single" sections (Hero, About, SiteText, JourneyQuote) have one row per language; "list" sections (products, journey steps, …) are ordered rows per language. Contact details (WhatsApp, email, Instagram, location) are one shared `ContactDetails` row (no `language`), edited in Dashboard > Contact details.
- **Dashboard:** forms are generated from `dashboard/sections.py` (`SINGLE`, `LIST`, `NAV`). Add fields there to make them editable.
- **Hosting:** Cloudflare Pages serves a static build (https://kopisangit.pages.dev). GitHub Pages is off. The owner's dashboard runs on Render; photos and a Litestream backup of the database live in S3. `.github/workflows/deploy.yml` builds and deploys on every push to `main` and every Publish. See `DEPLOYMENT.md`.
- **The robot commits to `main`:** after each Publish it saves `content/content.json` and new photos. Always `git pull` before starting work.

## Rules for code changes

- **No hard-coded visible text** in templates or views. Every visible text is per language: put it on a model (usually `SiteText`) and edit it in the dashboard. New `SiteText` fields need text for every language (in `seed_content.py` and in `content/content.json`).
- **Links must stay relative** because the static site may be served from a sub-folder: use `{% asset 'css/site.css' %}` and `{% media obj.image 'fallback.jpg' %}` from `site_content/templatetags/site_tags.py`, never `/static/…` or `/media/…` in public templates.
- **The public page must work as static HTML**: no forms, no server calls, no `{% csrf_token %}`. Anything interactive is plain JavaScript in `static/js/site.js`.
- **Migrations:** only change `site_content/models.py` in your own feature branch, pull `main` first, then `python manage.py makemigrations` and `migrate`. Never edit a migration that's already on `main`. If two migrations clash, tell me; don't delete files to fix it.
- **No explanatory comments or docstrings.** The only comments allowed mark pending work (something to remove or fill in later).
- **No new packages** without asking. If one is agreed, add it to `requirements.txt` with an exact version.
- **Never commit `.env`**, `db.sqlite3` or `dist/` (they're git-ignored). `.env.example` holds example settings only.
- Changed content through your local dashboard? Run `python manage.py export_content` and include `content/content.json` in a `content(...)` commit. (Content changed on the hosted dashboard is saved by the robot.)
- Keep CSS in `static/css/site.css` using the existing variables (`--gold`, `--bg`, `--card`, …) and BEM-style class names (`.product-card__name`). Mobile rules go in the `@media (max-width: 768px)` block at the bottom.

## Commands (Windows PowerShell, inside the activated `.venv`)

```powershell
python manage.py runserver 8001            # site: http://127.0.0.1:8001/  dashboard: /dashboard/
python manage.py test                       # run after every step that touches Python
python manage.py makemigrations; python manage.py migrate
python manage.py build_static               # writes dist/; open dist/index.html to check the static version
python manage.py export_content             # saves the database content to content/content.json
python manage.py loaddata content/content.json   # load the shared content into a fresh database
```

## Checking a step

- Look at the page in **every language** and at **390 px wide** (Chrome DevTools, Ctrl+Shift+M) as well as desktop.
- If Python changed: `python manage.py test` passes. Add or extend a test in `dashboard/tests.py` for new behaviour.
- If templates or links changed: run `build_static` and open `dist/index.html` and `dist/id/index.html` directly to make sure images and CSS still load.
