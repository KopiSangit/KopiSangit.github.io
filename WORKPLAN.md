# Kopi Sangit: team workplan (14–18 Dec 2026)

Three of us, eleven features (F1–F11, all in scope), one Django codebase. This file says **who builds what, where in the code it lives and when it counts as done**.

## The team

| Who | Features |
|---|---|
| **Jason** | F1 Language fixes + 中文 and 한국어 · F9 QR links · F10 Google results and reviews · F11 Other fixes · **deployment** · reviewing and merging PRs |
| **`asw11n99`** | F3 Clickable coffee journey with cards · F6 Contact over a photo · F7 Mobile layout · F8 Page weight |
| **`bobocharcharrrr`** | F2 Prices on products · F4 Stingless bees · F5 Remove the Export & Import cards |

| # | Feature | Owner | Priority |
|---|---|---|---|
| F1 | Language fixes + 中文 and 한국어 | Jason | High |
| F2 | Prices, pack size and stock on products | `bobocharcharrrr` | High |
| F3 | Clickable coffee journey with info cards | `asw11n99` | High |
| F4 | Stingless bees (kelulut) section | `bobocharcharrrr` | High |
| F5 | Remove the Export & Import **cards**; keep a line saying export/import is supported | `bobocharcharrrr` | High |
| F6 | Contact, map, hours, review link and footer over one photo | `asw11n99` | Medium |
| F7 | Mobile layout | `asw11n99` | High |
| F8 | Page weight | `asw11n99` | Low |
| F9 | QR links | Jason | Low |
| F10 | Google results and reviews | Jason | Medium |
| F11 | Other fixes | Jason | Medium |

**Django in one paragraph** (read this if Django is new to you): a **model** (`site_content/models.py`) is a database table. `makemigrations` turns a model change into a migration file, and `migrate` applies it. The **dashboard** builds its forms from the field lists in `dashboard/sections.py`. The public page gets its data from `site_content/content.py` (`build_context`) and shows it with **templates** in `templates/site/partials/`. CSS is in `static/css/site.css` and JavaScript in `static/js/site.js`. Change a model, run `makemigrations` and `migrate`, add the field to `sections.py`, show it in a template, and you're done.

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
3. **Migrations rule (important):** only one person changes `site_content/models.py` at a time, and always in their own branch. Merge order for model changes: **F1 (Jason) → F2 (`bobocharcharrrr`) → F4 (`bobocharcharrrr`) → F3 (`asw11n99`) → F6 (`asw11n99`) → F10 (Jason)**. Before you run `makemigrations`, pull `main` so migration numbers don't clash.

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
  - `seed_content.py`: add `zh` and `ko` blocks, or fill them in through the dashboard (everyone enters the 中文/한국어 text for their own sections).
- **Translation:** draft with a translator, then ask someone fluent to check, since it's the owner's brand voice.
- **Done when:** `/`, `/id/`, `/zh/` and `/ko/` each show only their own language, the switcher shows four tabs (desktop and mobile), and `dist/zh/index.html` and `dist/ko/index.html` are built.

### F9: QR links (Low, after F1 and F3)
- Each stage already has an anchor (`#step-01` … `#step-04`). F9 adds `?open=step-02` handling in `static/js/site.js`, so a QR code scanned at a stage opens that stage's cards directly, with each language using its own page (`/zh/?open=step-02`).
- Add a dashboard page listing every QR URL (language × stage) and a QR image for each. The `qrcode` package can generate the PNGs, or use a free online generator for printing.

### F10: Google results and reviews (Medium)
- `SiteText`: add `seo_title` and `seo_description` (per language). Use them in `<title>` and `<meta name="description">` in `home.html`.
- Link previews: add Open Graph tags (`og:title`, `og:description`, `og:image` pointing to the hero photo, `og:locale`). They need **absolute** URLs, so use `site_url`, which is already in the context.
- Review button: add a `google_review_url` field to the `ContactDetails` model (edited in Dashboard > Contact details), and a "Review us on Google" button in the contact section (only shown when it's set). Get the link from the owner's Google Business Profile > "Ask for reviews".
- **Done when:** pasting the live link into WhatsApp shows a preview card, and each language page has its own title.

### F11: Other fixes (Medium)
- **About heading order:** in `templates/site/partials/about.html`, the small heading ("For the World") currently shows above the title ("From Our Own Land,"). Put the title first so it reads "From Our Own Land, for the World", or fix the text in the dashboard if the owner prefers.
- **Stage photos:** replace the stock journey photos with real farm photos taken on site, through Dashboard > Journey steps > Edit > Image.
- **Menu highlight:** in `static/js/site.js`, highlight the menu link of the section currently on screen. Use an `IntersectionObserver` on the sections and add an `is-active` class to the matching link (there's already one observer in that file to copy from). Style `.navbar__links a.is-active` in the CSS.
- **WhatsApp button:** a round floating WhatsApp button in the bottom-right corner on every page (HTML in `home.html`, CSS in `site.css`), using the same `{{ whatsapp_link }}` the other buttons use.

### Deployment (Jason)
- Repo Settings > Pages > Source: **GitHub Actions**. **The repo is private**, so Pages needs GitHub Pro (free with the Student Developer Pack) on the owner account `whyisc0dingsohard`, or the repo must be made public.
- Settings > Secrets and variables > Actions > **Variables**: `SITE_URL`, and `CUSTOM_DOMAIN` once the domain moves.
- First deploy: Actions tab > "Build and deploy site" > Run workflow. Check the `*.github.io` link it prints.
- Custom domain: the owner (or whoever holds the registrar login) points `www.kopisangitbintan.com` to GitHub Pages. Do this last, after she has seen the new site.
- Details: `DEPLOYMENT.md`.

### Throughout
- Review and merge PRs at least twice a day.

---

## `asw11n99`

### F3: Clickable coffee journey with info cards (High)
- **What:** tap a stage (Plant, Harvest, Roast, Pack) to open its information cards. The owner adds and edits the cards herself.
- **Code:**
  - Model: `JourneyCard(OrderedLanguageModel)` with `step = ForeignKey(JourneyStep, related_name="cards", on_delete=CASCADE)`, plus `title`, `body` and an optional `image`.
  - Dashboard: list the cards under each step (a "Cards" button on the Journey steps list that goes to `/dashboard/journey/<step_id>/cards/`). `dashboard/views.py` already has generic list/edit/delete/move views; copy that pattern and filter by `step`.
  - Front end: in `templates/site/partials/journey.html`, make each step a `<button>` that opens a panel. Use a `<dialog>` element or an expanding panel, with no library. The cards render in the HTML (hidden), so it still works as a static site.
  - New to Django? Do the model and the dashboard part with Jason (an hour of pairing), then do the front end yourself.
- **Done when:** the owner can add a card in the dashboard, publish, and see it when tapping the stage on a phone.

### F7: Mobile layout (High)
Goal: the page is about half as long on a phone, the text is readable, and the language switch is always visible.
- In `static/css/site.css`, work inside `@media (max-width: 768px) { … }` at the bottom:
  - Less padding: `.section` to about `3rem 1.25rem`, and smaller gaps between cards.
  - The product cards and journey steps become horizontal swipe rows (`display:flex; overflow-x:auto; scroll-snap-type:x mandatory`) instead of tall stacks.
  - Body text at least 16 px; small labels (eyebrows) at least 12 px.
- **Language switch always visible:** in `templates/site/partials/navbar.html`, move the language switcher out of the mobile menu so it sits next to the hamburger button.
- Check at 360, 390 and 430 px widths.
- **Done when:** a screenshot of the full phone page is about half its current length, and nothing overlaps.

### F6: Contact over a photo (Medium)
- **What:** contact cards, map, opening hours, the Google review link and the footer all sit in one section over a full-width farm photo.
- **Code:**
  - `SiteText`: add `opening_hours` (per language, `TextField`) and a `contact_background` image. Run `makemigrations` after F3 is merged.
  - `templates/site/partials/contact.html` + `footer.html`: merge them into one section. The photo goes behind it (copy the overlay technique from `hero.html`: an `<img>` plus a dark gradient layer). Use a translucent dark panel so the text stays readable.
  - Review button: Jason adds `google_review_url` to `ContactDetails` in F10. Show the button only when it's set.
  - Map: `location.maps_embed_url` is built from the location name and address in Dashboard > Contact details; fix the location there if the pin is wrong (see "Known flaws").
- **Done when:** one section with everything on it, readable on a phone, in every language.

### F8: Page weight (Low, last)
- In `build_static.py`, after copying `media/`, resize any image wider than 1600 px and re-save it as JPEG quality 80 with Pillow. Optionally also save a `.webp` copy.
- Add `loading="lazy"` to every `<img>` except the hero, and `width`/`height` attributes so the page doesn't jump while loading.
- **Done when:** the built `dist/` is clearly smaller. Note the size before and after in the PR.

---

## `bobocharcharrrr`

Start with F5 (small, front-end only), then F2. F2 touches every Django layer once, and F4 repeats the same steps on a bigger scale.

### F5: Export & Import, cards out (High, start here)
- `templates/site/partials/export.html`: delete the `<div class="export__grid">…</div>` block (the cards). Keep the heading and intro text, and make the intro say that export and import are supported, e.g. "Export and import orders are welcome; contact us on WhatsApp", with the WhatsApp button below it (copy the button from `hero.html`).
- Change the intro text in Dashboard > Page text (both languages), not in the template.
- Remove the "Export features" entry and its `NAV` link from `dashboard/sections.py` (the table can stay in the database).
- **Done when:** the section is a short strip with no cards in every language, and the menu link still scrolls to it.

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

---

## Known flaws (not covered by F1–F11)

Pick these up if there's time, or hand them to the owner as notes. **Bold = worth fixing before hand-over.**

**Content and facts (need the owner)**
- **Map points to the wrong place:** the Google Maps embed copied from the old site is centred near Depok/Jakarta, not Bintan. The map is now built from the location name and address in Dashboard > Contact details: enter the farm's exact name/address there and check the pin.
- **Product photos are stock photos:** the three product cards use Unsplash coffee pictures, not her actual packs. Take real product photos on site.
- **Check the contact details work:** the email is `hello@kopisangit.com`, but the site's domain is `kopisangitbintan.com`. Send a test email and check that the Instagram handle exists.
- Check the claims: "5 Ha+", "7+ years", "24/7 WhatsApp service", "3 variants".

**Hosting and hand-over**
- **The repo is private:** GitHub Pages needs GitHub Pro on `whyisc0dingsohard`, or a public repo (see Deployment).
- **She can't publish on her own yet:** in "laptop mode", publishing means running Django plus a git push. Either one of us publishes for her, or set up the hosted dashboard (Option B in `DEPLOYMENT.md`, which has only been tested in parts).
- **The old site stays live until the domain moves:** the old Laravel site still has the seeded admin password `admin123`, an open `/api/translate` endpoint, and its database password written in the old repo's deploy notes. Change the old admin password now and retire the cPanel site after the switch.
- Visitor statistics are gone: the old dashboard counted visits, and a static site can't. Adding a free analytics script (e.g. GoatCounter or Cloudflare Web Analytics) is one line in `home.html`.

**Code**
- **A product without a photo shows a broken image:** `templates/site/partials/products.html` has no fallback image (journey steps do).
- **No size limit on uploads:** a 10 MB phone photo goes straight onto the site. Validate or resize on upload (pairs with F8).
- Replaced photos are never deleted: the old file stays in `media/`, gets copied into every build and stays in git history. Clean `media/` up before hand-over.
- `build_static` makes no `sitemap.xml`, `robots.txt` or `404.html` (the old site had the first two). Small add-on to F10.
- Visitors aren't sent to their own language automatically: a Chinese or Korean tourist lands on English. A small "中文?" hint based on the browser language could fit into F1.
- `seed_content.py` goes out of date once content is edited; `content/content.json` is the real source. Don't run `seed_content --reset` on a database with real edits.
- If the dashboard is ever hosted: there's no login rate-limiting, and `DJANGO_DEBUG` must be set to `false` there.
- Your laptop runs Python 3.14, while the GitHub build uses 3.13. Harmless now, but use features that work on both.

## Timeline

| Day | Jason | `asw11n99` | `bobocharcharrrr` |
|---|---|---|---|
| **Mon 14 Dec** | Everyone set up; start F1; Pages setup | Set up; read the README; start F7 | Set up; F5 |
| **Tue 15 Dec** | F1 merged; F10 | F7; pair with Jason on the F3 model | F2 |
| **Wed 16 Dec** | F11; review PRs | F3 | F2 merged; F4 |
| **Thu 17 Dec** | Farm photos on site (F11); F9 if time | F3 merged; F6 | F4 merged; enter 中文/한국어 content for your sections |
| **Fri 18 Dec** | Deploy, show the owner her dashboard, hand over | F8 if time; hand-over notes | Hand-over notes |

If we fall behind, F8 and F9 are the first to go (agreed lowest priority), then F6.

## Definition of done (every feature)
- [ ] Works in every language on the site
- [ ] Looks right on a phone (390 px) and on a laptop
- [ ] Anything the owner might want to change is editable in the dashboard, not hard-coded
- [ ] `python manage.py test` passes
- [ ] PR reviewed and merged by Jason
