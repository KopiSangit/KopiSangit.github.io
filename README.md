# Kopi Sangit – Django site

The Kopi Sangit Bawah Langit website rebuilt in Django:

- **Customer side:** one page per language (English at `/`, then `/id/`, `/zh/` and `/ko/`). It has the same sections and look as kopisangitbintan.com: hero, about, tagline, products, farm-to-cup journey, stats, buying and export information, and contact.
- **Admin side:** a multi-page dashboard at `/dashboard/`, laid out like the Laravel admin. It has an overview, hero, about, about features, products, journey steps, journey quote, statistics, contact details, publish and account pages.
- **Hosting:** the customer page is built into plain HTML/CSS/JS for **Cloudflare Pages** (https://kopisangit.pages.dev). The Publish button and pushes to `main` trigger a GitHub Actions workflow that rebuilds and deploys it. See `DEPLOYMENT.md`.

Stack: HTML, CSS and JavaScript (no framework or build step) plus Python/Django.

## Run it on your laptop

Needs **Python 3.12 or newer** (Django 6).

```powershell
cd KopiSangit
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata content/content.json   # or: python manage.py seed_content
python manage.py createsuperuser                 # your dashboard login
python manage.py runserver
```

- Site: http://127.0.0.1:8000/ and http://127.0.0.1:8000/id/
- Dashboard: http://127.0.0.1:8000/dashboard/
- Tests: `python manage.py test`
- Static build: `python manage.py build_static`, which writes to `dist/`. Open `dist/index.html` to check it.

`.env` holds local settings and is git-ignored. The owner edits contact details in Dashboard > Edit website > Contact & footer. `.env.example` is the template to share.

## How the project is laid out (and the Laravel equivalent)

| Here (Django) | Laravel version | What it is |
|---|---|---|
| `kopisangit/settings.py` | `config/` + `.env` | Settings; reads `.env` |
| `kopisangit/urls.py`, `dashboard/urls.py` | `routes/web.php` | URLs |
| `site_content/models.py` | `app/Models/` + migrations | Content tables (one row per language) |
| `site_content/views.py`, `content.py` | `HomeController` | Builds the public page |
| `dashboard/views.py`, `sections.py` | `app/Http/Controllers/Admin/*` | Admin pages |
| `templates/site/home.html` + `partials/` | `home.blade.php` + `partials/` | Public page templates |
| `templates/dashboard/` | `resources/views/admin/` | Admin templates |
| `static/css`, `static/js` | inline styles / scripts | Front-end files |
| `media/` | `storage/app/public` | Images (logo, photos, contact icons) |
| `site_content/management/commands/` | `database/seeders` + `artisan` commands | `seed_content`, `export_content`, `build_static` |
| `.github/workflows/deploy.yml` | (none: the Laravel site was uploaded to cPanel by hand) | CI/CD to Cloudflare Pages |

### Changes compared to the Laravel site
- The headings that were hard-coded in `HomeController` (e.g. "Our Products") are now editable in **Edit website**, in the part of the page they belong to.
- Contact details (WhatsApp, email, Instagram, location) are stored once, shared by all languages, and edited in **Edit website > Contact & footer**.
- On the Indonesian page, the Export heading and the scroll hint are now translated. On the live site they still show "Export & Import / Bring Kopi Sangit to the World" and "GULIR" in both languages.
- Tasting notes are one comma-separated field per product instead of a separate table.
- **Edit website (`/dashboard/editor/`):** the draft preview with an editing panel beside it. Each part of the page gets an "Edit ✎" button (only in this preview, never in the static build); its panel holds every text, photo and list item of that part. It is the only place to edit content: the old per-section pages (`/dashboard/list/…`, `/dashboard/edit/…`, `/dashboard/contact/`) now redirect to the matching part.
- **Changes since last publish:** every accepted Publish stores a copy of all content (`PublishSnapshot`, the same data as `export_content`). The Overview and Publish pages list what differs from that copy, grouped by the `PARTS` of the editor and by language, and the Publish button's dot uses the same comparison (`dashboard/changes.py`). Before the first Publish the comparison is with `content/content.json`. Which `SiteText` field belongs to which part is set in `PARTS` in `dashboard/sections.py`: a new field must be added there too (a test checks it). Its script and styles are in `dashboard/static/dashboard/`, so they stay out of `dist/`.
- **Coffee journey cards (F3):** tapping a step opens its information cards (about this stage, how it's grown, fun fact, try it here, other). The owner manages them in **Edit website > Farm to cup**, under each stage. Each step has a **link name** (e.g. `coffee-bushes`), and `#coffee-bushes` opens it with its cards. Moving a step up or down keeps its link; changing the link name changes it, so its QR sign needs a new code. Edit website > Farm to cup shows each step's full QR link. Language comes from the page path: `/id/#coffee-bushes`. QR signs printed with the old numbered links (`#stage-1` … `#stage-4`, and the older `#step-01` …) keep opening the stage that had that number when link names were added; a link to a deleted or renamed stage scrolls to the journey section.
- **Contact section (F6):** contact cards, map, opening hours and the old footer are one section over a full-width photo. Opening hours and the background photo are in **Edit website > Contact & footer**. The four cards are WhatsApp, Email, Instagram and Google review. The map and the review link point at the farm's Google Maps listing (Place ID `ChIJ0c8lXyx52TERapXhX5FwYcw`). These links are set in **Edit website > Contact & footer** (Google Maps link, embed URL, review link). If the map fields are empty, the map is built from the location name and address.

### Adding a new section (e.g. FAQ) or a language (e.g. Mandarin)
- **Section:** add a model in `site_content/models.py`, then run `makemigrations` and `migrate`. Add it to `dashboard/sections.py` (one entry plus one `NAV` link), load it in `site_content/content.py`, and add a partial in `templates/site/partials/` with one `{% include %}` in `home.html`.
- **Language:** the site has EN, ID, 中文 and 한국어. To add another (e.g. Japanese), add `("ja", "日本語")` to `SITE_LANGUAGES` in `settings.py` and run `makemigrations`. Every language tab, the language switcher and the static build (`dist/ja/`) pick it up automatically. Then fill in the content for that language in the dashboard.

## Images in `media/`
These were copied from the live site on 14 Dec 2026. The hero photo, the first journey photo and the contact icons are the owner's uploads. The other photos are Unsplash photos that the live site was hot-linking. Unsplash's licence allows this use, but real farm photos would be better.

| File | Used for |
|---|---|
| `logo.png` | Navbar, footer, favicon (a copy is in `static/img/` for the dashboard) |
| `hero/hero.webp` | Hero background |
| `about/about.webp` | About photo |
| `products/regular.webp`, `dark.webp`, `excelsa.webp` | Product cards |
| `journey/step-1-plant.webp` … `step-4-pack.webp` | Journey steps |
| `journey/quote.webp` | Big quote photo |
| `contact/whatsapp.png`, `email.png`, `instagram.png` | Contact cards |

Photos are stored as **WebP**, scaled to the widest size the page shows them (`image_max_width` on each model in `site_content/models.py`). Photos uploaded in the dashboard are converted automatically when saved. For photos added any other way, run `python manage.py optimize_images --delete-originals`, then `python manage.py export_content`. The logo and contact icons stay PNG at small sizes (192 px and 112 px), so they can still be swapped by replacing the file.
