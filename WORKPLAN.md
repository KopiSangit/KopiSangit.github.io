# Kopi Sangit: team workplan (14–18 Dec 2026)

Three of us, eleven features (F1–F11), one Django codebase. This file says **who builds what, where in the code it lives and when it counts as done**.

## The team

| Who | Background | Focus |
|---|---|---|
| **Jason** | Most experienced, wrote the Django port | The hard, cross-cutting work: languages, the journey cards, reviewing and merging everyone's work, deploying |
| **Dev** (can code, new to Django) | Programming yes, Django no | Features that follow one clear Django pattern from start to finish: model → migration → dashboard form → template |
| **Designer** (new to coding) | Little coding experience | Front-end only: HTML templates, CSS and a little JavaScript. No models, no migrations |

Put your real names in the table above when you open this file.

## Who does what

| # | Feature | Owner | Priority | Size |
|---|---|---|---|---|
| F1 | Language fixes + 中文 and 한국어 | **Jason** (Designer enters content) | High | L |
| F2 | Prices, pack size and stock on products | **Dev** | High | M |
| F3 | Clickable coffee journey with info cards | **Jason** (Designer styles the cards) | High | L |
| F4 | Stingless bees (kelulut) section | **Dev** | High | M |
| F5 | Remove the Export & Import cards; keep a line saying export/import is supported | **Designer** | High | S |
| F6 | Contact over a photo | Not doing | – | – |
| F7 | Mobile layout | **Designer** | High | M |
| F8 | Page weight (compressed, lazy-loaded photos) | **Dev** | Low | S |
| F9 | QR links (right stage, right language) | **Jason** | Low | S |
| F10 | Google results and reviews | **Dev** | Medium | S |
| F11 | Other fixes | Split: see below | Medium | S |

Rough load: Jason has F1, F3, F9 and part of F11, plus all reviews. Dev has F2, F4, F10 and F8. Designer has F5, F7, two F11 items and the content entry for F1.

---

## Before anyone starts (Jason, today)

1. Everyone clones the repo and runs it locally:
   ```powershell
   git clone https://github.com/whyisc0dingsohard/KopiSangit.git
   cd KopiSangit
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   python manage.py migrate
   python manage.py loaddata content/content.json
   python manage.py createsuperuser
   python manage.py runserver
   ```
   In VS Code, the same steps are under **Terminal > Run Task > "Kopi Sangit: …"**.
2. Read `README.md`. Its "How the project is laid out" table maps every folder to the Laravel version.
3. **Migrations rule (important):** only one person changes `site_content/models.py` at a time, and always in their own branch. Merge order: **F1 → F2 → F4 → F3 → F10**. Before you run `makemigrations`, pull `main` so migration numbers don't clash.

## How we work with git

- One branch per feature: `f2-prices`, `f7-mobile` and so on. Never commit straight to `main`.
- Push the branch, open a Pull Request, and Jason reviews and merges.
- Before opening a PR: `python manage.py test` passes, and you have looked at the page on a phone-sized window (Chrome DevTools, 390 px wide).
- Changed content in the dashboard? Run `python manage.py export_content` and commit `content/content.json` in the same PR.
- Every merge to `main` deploys automatically through GitHub Actions.

---

## Jason

### F1: Language fixes + 中文 and 한국어 (High)
- **What:** no mixed languages on any page, plus two new languages.
- **Code:**
  - `kopisangit/settings.py`: set `SITE_LANGUAGES = [("en","EN"), ("id","ID"), ("zh","中文"), ("ko","한국어")]`, then run `makemigrations` (the language choices change).
  - `templates/site/home.html`: fonts. Source Sans and Libre Baskerville have no Chinese or Korean characters, so add Noto Sans SC / Noto Sans KR from Google Fonts as fallbacks in the `--sans` and `--serif` variables in `static/css/site.css`.
  - Find any remaining hard-coded English or Indonesian, e.g. `grep -rn "Google Maps" templates/`, the `<title>` text in `home.html`, and the dashboard's "Saved" messages if the owner wants them in Bahasa.
  - `seed_content.py`: add `zh` and `ko` blocks, or fill them in through the dashboard (see Designer's task).
- **Translation:** draft with a translator, then ask someone fluent to check, since it's the owner's brand voice.
- **Done when:** `/`, `/id/`, `/zh/` and `/ko/` each show only their own language, the switcher shows four tabs (desktop and mobile), and `dist/zh/index.html` and `dist/ko/index.html` are built.

### F3: Clickable coffee journey with info cards (High)
- **What:** tap a stage (Plant, Harvest, Roast, Pack) to open its information cards. The owner adds and edits the cards herself.
- **Code:**
  - Model: `JourneyCard(OrderedLanguageModel)` with `step = ForeignKey(JourneyStep, related_name="cards", on_delete=CASCADE)`, plus `title`, `body` and an optional `image`.
  - Dashboard: list the cards under each step (a "Cards" button on the Journey steps list that goes to `/dashboard/journey/<step_id>/cards/`). `dashboard/views.py` already has generic list/edit/delete/move views; copy that pattern and filter by `step`.
  - Front end: in `templates/site/partials/journey.html`, make each step a `<button>` that opens a panel. Use a `<dialog>` element or an expanding panel, with no library. The cards render in the HTML (hidden), so it still works as a static site.
  - Designer styles the card panel once the HTML is in (pair for an hour).
- **Done when:** the owner can add a card in the dashboard, publish, and see it when tapping the stage on a phone.

### F9: QR links (Low, after F1 and F3)
- Each stage already has an anchor (`#step-01` … `#step-04`). F9 adds `?open=step-02` handling in `static/js/site.js`, so a QR code scanned at a stage opens that stage's cards directly, with each language using its own page (`/zh/?open=step-02`).
- Add a dashboard page listing every QR URL (language × stage) and a QR image for each. The `qrcode` package can generate the PNGs, or use a free online generator for printing.

### F11 (Jason's part)
- **About heading order:** in `templates/site/partials/about.html`, the small heading ("For the World") currently shows above the title ("From Our Own Land,"). Put the title first so it reads "From Our Own Land, for the World", or fix the text in the dashboard if the owner prefers.
- **Stage photos:** replace the stock journey photos with real farm photos taken on site, through Dashboard > Journey steps > Edit > Image.

### Throughout
- Review and merge PRs, at least twice a day.
- Deploy: set up GitHub Pages (Settings > Pages > Source: GitHub Actions) and the Actions variables (see `DEPLOYMENT.md`).

---

## Dev (can code, new to Django)

Start with F2. It touches every Django layer once, so after it F4 is the same steps again on a bigger scale.

**Django in one paragraph:** a **model** (`site_content/models.py`) is a database table. `makemigrations` turns a model change into a migration file, and `migrate` applies it. The **dashboard** builds its forms automatically from the field list in `dashboard/sections.py`. The public page gets its data from `site_content/content.py` (`build_context`) and shows it with **templates** in `templates/site/partials/`. That's the whole loop.

### F2: Prices on products (High)
- `site_content/models.py`, `Product`: add
  - `price = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True)` (Rupiah has no cents),
  - `pack_size = models.CharField(max_length=40, blank=True)` (e.g. "250 g"),
  - `in_stock = models.BooleanField(default=True)`.
- Run `python manage.py makemigrations` and then `migrate`.
- `dashboard/sections.py`: add the three fields to `LIST["products"]["fields"]`, and `price` and `in_stock` to `"columns"`.
- `templates/site/partials/products.html`: show `Rp 85.000 · 250 g` and an "Out of stock" label. Format the price with a small template filter in `site_content/templatetags/site_tags.py` (e.g. `{{ p.price|rupiah }}`), because Indonesia uses dots as thousands separators.
- Add the "Out of stock" text to `SiteText` so it's translated.
- **Done when:** the owner sets a price in the dashboard, it shows on every language page, and there's a test in `dashboard/tests.py` (copy `test_hidden_product`).

### F4: Stingless bees (High)
Follow README > "Adding a new section", step by step:
1. Model `BeeSection(LanguageModel)` with `eyebrow`, `title`, `description` and `image`, one per language (copy `About`). If the owner sells honey, add a `BeeProduct` list, or reuse `Product` with a category field (ask Jason first).
2. `dashboard/sections.py`: add a `SINGLE` entry plus a `NAV` link.
3. `site_content/content.py`: add `"bees": BeeSection.objects.filter(language=language).first()`.
4. `templates/site/partials/bees.html`: copy `about.html` as a starting point and `{% include %}` it in `home.html` after the journey section. Add a menu item to `SiteText` (`nav_bees`) and to the `nav` list in `content.py`.
5. Seed the EN and ID text in `seed_content.py`, with real photos of the kelulut hives.
- **Done when:** the section and its menu link appear in every language, and the owner can edit it.

### F10: Google results and reviews (Medium)
- `SiteText`: add `seo_title` and `seo_description` (per language). Use them in `<title>` and `<meta name="description">` in `home.html`.
- Link previews: add Open Graph tags (`og:title`, `og:description`, `og:image` pointing to the hero photo, `og:locale`). They need **absolute** URLs, so use `site_url`, which is already in the context.
- Review button: add `GOOGLE_REVIEW_URL` to `.env` and `settings.CONTACT`, and a "Review us on Google" button in the contact section (only shown when it's set). Get the link from the owner's Google Business Profile > "Ask for reviews".
- **Done when:** pasting the live link into WhatsApp shows a preview card, and each language page has its own title.

### F8: Page weight (Low, last)
- In `build_static.py`, after copying `media/`, resize any image wider than 1600 px and re-save it as JPEG quality 80 with Pillow. Optionally also save a `.webp` copy.
- Add `loading="lazy"` to every `<img>` except the hero, and `width`/`height` attributes so the page doesn't jump while loading.
- **Done when:** the built `dist/` is clearly smaller. Note the size before and after in the PR.

---

## Designer (new to coding: HTML/CSS/JS only)

You only touch `templates/site/`, `static/css/site.css` and `static/js/site.js`, so you can't break the database. Run the server, edit a file, save, and refresh the browser. Use Chrome DevTools (F12) and its phone view (Ctrl+Shift+M) all the time.

### F5: Export & Import, cards out (High, start here)
- `templates/site/partials/export.html`: delete the `<div class="export__grid">…</div>` block (the cards). Keep the heading and intro text, and make the intro say that export and import are supported, e.g. "Export and import orders are welcome; contact us on WhatsApp", with the WhatsApp button below it (copy the button from `hero.html`).
- Change the intro text in Dashboard > Page text (both languages), not in the template.
- Tell Jason so the "Export features" page can be removed from the dashboard menu (`dashboard/sections.py`).
- **Done when:** the section is a short strip with no cards in every language, and the menu link still scrolls to it.

### F7: Mobile layout (High)
Goal: the page is about half as long on a phone, the text is readable, and the language switch is always visible.
- In `static/css/site.css`, work inside `@media (max-width: 768px) { … }` at the bottom:
  - Less padding: `.section` to about `3rem 1.25rem`, and smaller gaps between cards.
  - The product cards and journey steps become horizontal swipe rows (`display:flex; overflow-x:auto; scroll-snap-type:x mandatory`) instead of tall stacks.
  - Body text at least 16 px; small labels (eyebrows) at least 12 px.
- **Language switch always visible:** in `templates/site/partials/navbar.html`, move the language switcher out of the mobile menu so it sits next to the hamburger button.
- Check at 360, 390 and 430 px widths.
- **Done when:** a screenshot of the full phone page is about half its current length, and nothing overlaps.

### F11 (Designer's part)
- **Menu highlight:** in `static/js/site.js`, highlight the menu link of the section currently on screen. Use an `IntersectionObserver` on the sections and add an `is-active` class to the matching link (there's already one observer in that file to copy from). Style `.navbar__links a.is-active` in the CSS.
- **WhatsApp button:** a round floating WhatsApp button in the bottom-right corner on every page (HTML in `home.html`, CSS in `site.css`), using the same `{{ whatsapp_link }}` the other buttons use.

### F1 support: content entry
- Once Jason has added 中文 and 한국어, enter the translated text for every section in the dashboard (switch tabs to ZH or KO on each page). Jason gives you the translations; you check that nothing overflows or looks broken in those languages on desktop and phone.

---

## Timeline

| Day | Jason | Dev | Designer |
|---|---|---|---|
| **Mon 14 Dec** | Everyone set up and running; start F1 | Set up; read the README; start F2 | Set up; F5 |
| **Tue 15 Dec** | F1 merged; start F3 | F2 merged; start F4 | F7 |
| **Wed 16 Dec** | F3; review PRs | F4 merged; F10 | F7 merged; F11 items |
| **Thu 17 Dec** | F11 photos (taken on site); F9 if time | F8 if time; help with testing | F1 content entry; final phone checks |
| **Fri 18 Dec** | Deploy, show the owner the dashboard, hand over | Hand-over notes | Hand-over notes |

If we fall behind, F8 and F9 are the first to go (agreed lowest priority), then F10.

## Definition of done (every feature)
- [ ] Works in every language on the site
- [ ] Looks right on a phone (390 px) and on a laptop
- [ ] Anything the owner might want to change is editable in the dashboard, not hard-coded
- [ ] `python manage.py test` passes
- [ ] PR reviewed and merged by Jason
