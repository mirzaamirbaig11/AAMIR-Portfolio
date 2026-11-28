# MASTER PROMPT — AAMIR PERSONAL FREELANCING WEBSITE

## 0. Before you write any code

- You are working in `C:\Users\mirza\Documents\aamir-portfolio` on Windows.
- Inspect the folder first. Do not overwrite anything that already exists without checking it.
- Files already provided in this folder:
  - `docs/design-reference.png`: the approved homepage mockup. **This is the exact design to build.** Open it and study it before writing any CSS.
  - `app/static/images/portrait.png`: my anime-style portrait (curly dark hair, full beard, side profile, navy shirt with white shoulder stripes). If this file is missing, stop and ask me for it. Never generate, swap or stock-replace my portrait.
- Act as a senior full-stack Python developer, UI/UX designer and security engineer. Build a real, working, production-ready app with a full backend and a secure admin panel, not a static prototype.
- Work in phases (listed in section 14). Finish and test each phase before starting the next. Do not stop after the homepage.

---

## 1. Tech stack (fixed)

- **Backend:** Python 3.11+, Flask (app factory + blueprints), Flask-SQLAlchemy with SQLAlchemy 2.x style, PostgreSQL (psycopg2-binary), Flask-Migrate/Alembic, Flask-Login, Flask-WTF (CSRF on every form), Werkzeug password hashing, Flask-Limiter, python-dotenv, email-validator.
- **Frontend:** Jinja2 templates, HTML5, CSS3, vanilla JS, Lucide icons (local copy or CDN with SRI), devicon SVGs for tech logos.
- **No React or Next.js.** No CSS frameworks; write custom CSS with variables.
- **Prod:** Gunicorn behind Nginx on Linux. Never use the Flask dev server in production.
- Must run locally on Windows (PowerShell) and deploy on Linux.

---

## 2. Design — match `docs/design-reference.png` exactly

### Design tokens (CSS variables)
- `--cream: #F6EEDF` (page/frame inner background)
- `--ink: #0B0B0B` (frame, nav, text, primary button)
- `--yellow: #FDD835` (portrait blob, Hire Me button, arrow circles, underline strokes)
- `--lime: #9BE22B` (small status dots)
- `--card: #FFFFFF` with `1.5px solid var(--ink)` borders on outlined cards
- Radius: frame 36px, buttons fully pill-shaped, cards 18px.
- Fonts (Google Fonts, `display=swap`): **Anton** for oversized condensed headlines, **Inter** (or "Inter Tight") for body/UI. Headlines use uppercase, tight line-height (~0.9) and slight negative letter-spacing.

### Page frame
- The whole page sits inside a **thick black rounded frame** (~14px black border, 36px radius, small outer margin) on every page, desktop and mobile.

### Navbar (as in the mockup)
- Left: wordmark **"AAMIR°"** (bold, small superscript circle).
- Center: a **black tab that hangs from the top frame edge** with angled/curved shoulders on both sides, containing Home, Services, Projects, About, Contact in white. The active link gets a **yellow underline bar**.
- Right: **"Hire Me ↗"** yellow pill button with black border.
- Mobile (<900px): wordmark + hamburger. The menu opens as a full-height black overlay with large uppercase links. Use focus trapping, close on Esc, and `aria-expanded`.

### Hero (homepage)
- Small outlined pill above the headline: lime dot + "Freelance Developer".
- Headline (Anton, huge, ~clamp(64px, 9vw, 150px)): **"TURNING IDEAS INTO DIGITAL REALITY."** split across 3 lines, with a **hand-drawn yellow underline stroke** (inline SVG) under the last line.
- To the right of the last headline line: a thin vertical divider, then the description: "I design and develop modern websites and mobile applications that help businesses grow, connect with customers and turn ideas into reality."
- Buttons: **"Explore My Work ↗"** (black pill) → `/projects`; **"Let's Work Together →"** (outlined pill with a yellow circle arrow) → `/contact`.
- Right column: **large yellow rounded blob** (CSS shape or SVG) with a **black 4-point sparkle star** top-right, and `portrait.png` overlapping it, bottom-aligned. A floating white card on the bottom-right edge reads **"Aamir / Full-Stack Developer"** with a lime online dot. Gentle entrance animation (fade + slide up), plus a slow float on the star.
- Under the buttons: an outlined stats box with 3 columns separated by thin lines:
  - `{published_projects_count}+` Projects (live count from DB)
  - `{published_skills_count}+` Skills (live count from DB)
  - "Web + Mobile" / "Development". **Do not** use "100% Client Focus" or any invented metric.
- Next to the stats: vertical divider, the "TECH STACK" label (letter-spaced), and a row of rounded-square outlined icon tiles (Python, React, TypeScript, Next.js, Flask, PostgreSQL, GitHub…) loaded from the **skills table** (`show_in_hero = true`), ordered by `display_order`.

### Featured work row (homepage)
- Left: a yellow dot + "FEATURED WORK" (letter-spaced), and the Anton headline **"SELECTED PROJECTS."** with a yellow underline stroke.
- Right: 3 project cards. Each card has a coloured top area containing the thumbnail (device mockup look), and a white bottom bar with a small logo/icon, **name** (bold), category subtitle, and a yellow circle → arrow linking to the project detail page. Hover: lift 4px, arrow rotates −45°.

### Rest of homepage (same visual language)
Services preview, About preview (portrait again), skills by category, work process (4 numbered steps: Discover → Design → Develop → Deliver), big black CTA band ("HAVE AN IDEA? LET'S BUILD IT." + buttons), and footer (black, wordmark, nav, social icons, copyright from settings).

### Rules
- Asymmetrical, editorial layouts. No generic template look, no heavy gradients, no glassmorphism.
- Responsive breakpoints: 375, 390, 768, 1024, 1440. Re-compose for mobile rather than shrinking: the hero stacks with the portrait **above** the headline, the stats box becomes 3 compact columns, tech tiles wrap or scroll inside their own container (never page overflow), and cards stack. **No horizontal page scroll at any width.**
- Animations: IntersectionObserver scroll reveals, hover effects, smooth scroll, back-to-top button, a lightweight page-load fade. Respect `prefers-reduced-motion` (disable all of them).

---

## 3. Branding & content

- Brand: **AAMIR**. Designation: "Independent Developer & Digital Solutions".
- Tagline: "TURNING IDEAS INTO DIGITAL REALITY."
- About title: "THE DEVELOPER BEHIND THE IDEAS."
- About intro: "I'm Aamir, a developer passionate about building useful digital products, beautiful interfaces and powerful web experiences."
- **Never invent** testimonials, client names, revenue, awards, years of experience or employment history.

---

## 4. Public pages & routes

| Route | Content |
|---|---|
| `/` | Homepage as described above |
| `/services` | All published services: icon, title, description, features list, optional image, CTA → `/contact?service=<slug>` |
| `/projects` | All published projects, category filter chips (vanilla JS, no reload), card grid |
| `/projects/<slug>` | Detail page: hero with thumbnail, short + long description, technologies, features, screenshot gallery (lightbox), link buttons, prev/next project. 404 for unpublished projects. |
| `/about` | Portrait, editable about text, development approach, skills by category, process, CTA |
| `/contact` (and `/hire-me` → redirect) | Contact details + inquiry form + WhatsApp button |
| `/sitemap.xml`, `/robots.txt` | Dynamic sitemap including all published project slugs; robots disallows `/admin` |
| 404 / 500 | Custom pages in the same design |

### Project link buttons (strict rules)
- Live URL present → **"Visit Live Website"**; Demo URL present → **"View Demo"**; GitHub URL present → **"View Source Code"**.
- Empty URL → no button rendered at all.
- External links use `target="_blank" rel="noopener noreferrer"`.
- All URLs come from the database. Nothing is hardcoded in templates.

---

## 5. Database (PostgreSQL) — models

Use timestamps (`created_at`, `updated_at`) on all tables, plus proper FKs, unique constraints and indexes.

- **admin_users**: id, email (unique), password_hash, is_active, last_login_at, failed_attempts, locked_until
- **project_categories**: id, name (unique), slug (unique), display_order
- **projects**: id, name, slug (unique, indexed), short_description, long_description, category_id (FK), features (one item per line in a Text field, or a JSON list), live_url, demo_url, github_url, thumbnail_path, card_color (hex, for the card's top area), is_concept (bool), is_featured, is_published, display_order
- **project_images**: id, project_id (FK, cascade delete), image_path, caption, display_order
- **technologies**: id, name (unique); **project_technologies**: project_id + technology_id (composite PK)
- **skill_categories**: id, name (unique), display_order
- **skills**: id, name, category_id (FK), icon_key (devicon/lucide name) **or** icon_path (uploaded SVG/PNG), proficiency (0–100, nullable), show_in_hero, is_published, display_order. Unique on (name, category_id).
- **services**: id, title, slug (unique), description, icon_key, features (list), image_path, is_published, display_order
- **inquiries**: id, full_name, email, phone, service (string), budget (nullable), description, status (`new` | `contacted` | `completed`, indexed), ip_hash, created_at
- **profile_settings** (single row): name, designation, hero_heading, hero_description, about_title, about_intro, about_body, approach_text, portrait_path, hero_badge_text
- **social_links**: id, platform (unique: whatsapp, x, github, email, linkedin), url, is_active, display_order
- **website_settings** (single row): site_title, meta_description, footer_text, contact_email, contact_phone, copyright_year, og_image_path

### Migrations
Generate them with Flask-Migrate and commit the `migrations/` folder. `flask db upgrade` must build a fresh DB from zero.

### Seed (`flask seed`, idempotent: safe to run twice)
- **Projects:**
  1. **Refixx Home Services**: home services marketplace connecting customers with service professionals. Features: customer app, worker app, admin dashboard, service categories, booking management, worker assignment, payment management, booking tracking. URLs empty.
  2. **AURA Clothing Store**: online clothing & fashion shopping platform. Features: product browsing, shopping experience, product management, admin dashboard, Stripe PaymentIntent integration, coupons & discounts, reviews & ratings. URLs empty.
  3. **BookNest**: modern book discovery and reading platform. URLs empty.
  4. **Travel Website**: live_url `https://travel.shiwansh.com`
  5. **Real Estate Website**: live_url `https://rhrealestate.ssinterns.com`
  6. **Business Website Concept**: `is_concept = true`
  7. **Analytics Dashboard Concept**: `is_concept = true`
  - Projects 1–3 featured. Concept projects show a visible **"Concept"** badge everywhere they appear.
  - Thumbnails: generate clean SVG device-mockup placeholders per project (coloured background + simple UI shapes, styled like the mockup cards), stored in `static/images/projects/`. They are real files, replaceable from admin.
- **Skill categories & skills:**
  - Programming: Python, JavaScript, TypeScript, SQL
  - Frontend: HTML, CSS, React, React Native, Next.js
  - Backend: Flask, FastAPI, REST APIs
  - Database: PostgreSQL, SQLAlchemy
  - Tools: Git, GitHub, VS Code
  - `show_in_hero = true` for Python, React, TypeScript, Next.js, Flask, PostgreSQL, GitHub.
- **Services (8):** Website Development, Mobile Application Development, E-commerce Development, UI/UX Design, Backend & API Development, Database Design and Integration, Website Redesign, Custom Software Development. Each gets a real description and 3–5 features.
- **Social links:**
  - WhatsApp `https://wa.me/919117429345`
  - X `https://x.com/AamirMi79551506`
  - GitHub `https://github.com/mirzaamirbaig11`
  - Email `mailto:mirzaamir9991@gmail.com`
- **Settings:** contact phone `+91 9117429345`, contact email `mirzaamir9991@gmail.com`, `portrait_path = images/portrait.png`.

---

## 6. Admin dashboard (`/admin`)

Use a separate admin base template that is clean, functional and on brand (cream/black/yellow), with a sidebar that turns into a top drawer on mobile.

- **Login** at `/admin/login`. **There is no registration page anywhere.**
- **Dashboard:** counts (total/published projects, total/published skills, total services, new inquiries), the 5 latest inquiries, and the 5 most recently updated items.
- **Projects:** list (search, filter by category/status, drag or ↑↓ reorder), create, edit, delete (with confirm modal), publish toggle, featured toggle, thumbnail upload, **multiple screenshot upload** (with delete and reorder of individual images), technologies as tag input, features one per line, live/demo/github URL fields, auto-slug from name (editable, unique-checked), category select, card colour picker, concept checkbox.
- **Skills:** CRUD, category select (plus managing categories themselves), icon picker (devicon/lucide key with live preview) **or** custom icon upload (SVG/PNG), proficiency (optional), show-in-hero toggle, publish toggle, ordering.
- **Services:** CRUD, publish toggle, ordering, icon, features, optional image.
- **About / Profile:** edit name, designation, hero heading/description, badge text, about title/intro/body, approach text; upload or replace portrait (shows a preview).
- **Social links:** edit URL and active state for each platform.
- **Website settings:** title, meta description, footer text, contact details, copyright year, OG image.
- **Inquiries:** table with search (name/email/description), status filter, date sort, detail view, mark as new/contacted/completed, delete, and a **"Reply on WhatsApp"** button prefilled with the client's details.
- All changes reflect on the public site immediately (no caching of DB content).

---

## 7. Security (mandatory)

- Passwords hashed with Werkzeug (scrypt/pbkdf2). Create the first admin only via the CLI `flask create-admin` (prompts for email + password with confirmation, min 10 chars). **No hardcoded passwords.**
- Every `/admin/*` route except login sits behind `@login_required` via a blueprint `before_request`.
- CSRF on every form and every POST, including AJAX (send the token in a header).
- **Rate limit login** to 5/minute per IP (Flask-Limiter). Lock the account for 15 minutes after 5 failed attempts. Use generic error messages.
- Session: `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE='Lax'`, `SESSION_COOKIE_SECURE` and `REMEMBER_COOKIE_SECURE` true in production, session regenerated on login, 8-hour lifetime.
- Security headers (via `after_request`): CSP (allow only self + required font/icon CDNs), X-Content-Type-Options, X-Frame-Options DENY, Referrer-Policy strict-origin-when-cross-origin, HSTS in production.
- **URL validation:** only `http`/`https` with a valid host. Reject `javascript:`, `data:`, `file:` and so on. Enforce this in both the WTForms validator and a model-level check.
- **Uploads:** allowlist extensions (jpg, jpeg, png, webp, svg for icons only). Verify real content with Pillow (`Image.verify()`); sanitise SVGs (reject `<script>`, `on*=` attributes and `javascript:`). Use `secure_filename` plus a UUID rename, `MAX_CONTENT_LENGTH` of 5 MB, and store in `app/static/uploads/<type>/`. Convert large raster images to WebP (max 1600px wide) and generate thumbnails.
- SQLAlchemy ORM only (no string-built SQL). Escape all output via Jinja autoescape; never use `|safe` on user content.
- All secrets come from `.env` (`SECRET_KEY`, `DATABASE_URL`, `MAIL_*`). Ship `.env.example`; `.gitignore` excludes `.env`, `uploads/`, venv and `__pycache__`.
- Store the inquiry submitter's IP only as a salted hash.

---

## 8. Contact / Hire Me

- Show: Name Aamir, WhatsApp +91 9117429345 (link `https://wa.me/919117429345`), X, GitHub, Email. All pulled from the social_links/settings tables. All must work.
- Form fields: Full Name*, Email*, Phone*, Service Required* (select populated from published services, preselected from `?service=`), Budget (optional select: < ₹10k, ₹10k–25k, ₹25k–50k, ₹50k–1L, 1L+, Not sure), Project Description* (min 20 chars).
- Client-side validation (inline messages), server-side validation (WTForms), a loading state on the submit button, success/failure feedback, and a honeypot field. Rate limit: 5 submissions per hour per IP.
- On success: save to DB, then show a success panel with a **"Also send on WhatsApp"** button whose `https://wa.me/919117429345?text=` link is prefilled with the submitted details (URL-encoded).
- **Optional email notification:** if `MAIL_SERVER` etc. are set in `.env`, send an email to the admin with smtplib/Flask-Mail. Only say "email sent" if sending actually succeeded. If mail isn't configured or fails, log it and still save the inquiry.

---

## 9. SEO & performance

- Unique `<title>` + meta description per page (project pages use the project name/short description). Add Open Graph + Twitter card tags, a canonical URL and a favicon (an "A°" SVG + PNG fallback).
- Semantic HTML: one `<h1>` per page and a logical heading order. Every image gets alt text (projects: "<name> preview").
- `loading="lazy"` + width/height on all non-hero images; preload the portrait in the hero. Minimal JS, deferred.

---

## 10. Project structure

```
aamir-portfolio/
  app/
    __init__.py          # create_app factory
    config.py            # Dev / Test / Prod configs
    extensions.py        # db, migrate, login_manager, csrf, limiter
    cli.py               # create-admin, seed
    models/              # one module per domain
    forms/
    services/            # upload handling, url validation, slug, whatsapp link, mail
    routes/public.py, routes/admin/*.py
    templates/base.html, templates/components/, templates/public/, templates/admin/, templates/errors/
    static/css/ (tokens.css, base.css, public.css, admin.css), static/js/, static/images/, static/uploads/
  migrations/
  tests/
  docs/design-reference.png
  requirements.txt, run.py (dev only), wsgi.py, gunicorn.conf.py
  .env.example, .gitignore, README.md
```
Keep business logic out of templates and use reusable Jinja macros (button, project card, skill tile, section heading).

---

## 11. Tests (pytest, against a real PostgreSQL test DB set by `TEST_DATABASE_URL`)

Cover: every public page returns 200; unpublished project returns 404 and is hidden from lists; skills and services render from the DB and update after admin edits; admin login success/failure, lockout and rate limit; every admin route redirects when logged out; Projects/Skills/Services CRUD; URL validation (accepts https, rejects `javascript:`/`data:`/`ftp:`); link buttons appear only when URLs exist; contact form valid/invalid/honeypot and DB storage; inquiry status changes; upload rejects a wrong type, a fake image and an oversized file; CSRF enforced when enabled; sitemap includes published slugs only.

Also run `ruff check .` (fix all issues) and start the app under Gunicorn-compatible `wsgi:app` (on Windows, use `waitress` or just an import check) to confirm it boots.

---

## 12. Responsive QA

Using Playwright (or careful manual checks), load `/`, `/services`, `/projects`, a project detail page, `/about`, `/contact` and `/admin` at **375, 390, 768, 1024 and 1440** widths. Confirm `document.documentElement.scrollWidth <= window.innerWidth`, with no overlapping text, no broken images, and a working nav. Compare the 1440 homepage against `docs/design-reference.png` and fix any visible differences.

---

## 13. README.md

Include: Windows setup (install Python + PostgreSQL, `py -m venv venv`, `venv\Scripts\activate`, `pip install -r requirements.txt`), creating the DB/user in psql, copying `.env.example` → `.env`, `flask db upgrade`, `flask seed`, `flask create-admin`, `flask run`, running tests. Production on Ubuntu: Gunicorn systemd service, Nginx config (static files, `client_max_body_size 6M`), Certbot HTTPS, domain DNS setup, setting `FLASK_ENV`/production config, and backups (daily `pg_dump` cron + backing up `static/uploads`).

---

## 14. Build phases (do them in order, test after each)

1. Skeleton, config, extensions, models, migrations, seed, CLI → `flask db upgrade && flask seed` works.
2. Base layout + design system (frame, nav, footer, tokens) → homepage matching the mockup.
3. Remaining public pages, project detail, contact form + WhatsApp, SEO files.
4. Admin auth + security layer.
5. Admin modules: projects, skills, services, profile/about, socials, settings, inquiries.
6. Tests, lint, responsive QA, fixes.
7. README and final check against the acceptance list below.

## 15. Acceptance checklist (all must pass)

- [ ] Homepage visually matches `docs/design-reference.png`, with my real portrait
- [ ] All public pages work on desktop, tablet and mobile with no horizontal scroll
- [ ] Services, skills and projects all load from PostgreSQL; admin edits show up immediately
- [ ] I can add, edit, delete, reorder and publish/unpublish skills, services and projects
- [ ] I can edit every project's Live/Demo/GitHub URL; buttons show only when a URL exists
- [ ] Travel and Real Estate live URLs are preloaded and open in a new tab
- [ ] Contact form saves to the DB; the WhatsApp button and all social links work
- [ ] Admin is secure (no registration page, hashed passwords, CSRF, rate limit, lockout, safe uploads)
- [ ] Migrations, seed and create-admin work on a fresh database
- [ ] Tests pass, ruff is clean, README is complete
- [ ] No TODOs, fake buttons, placeholder links or invented claims remain

---

## FINAL WORK REPORT (required)

When everything is done, give me a **final work report** that includes:
1. What you built, phase by phase.
2. The full file/folder tree you created.
3. Exact commands I need to run on Windows to start it (in order).
4. Test results (number passed/failed) and the lint result.
5. Responsive QA results for each width.
6. Any acceptance-checklist item that is **not** fully done, and why.
7. Anything I need to provide or decide (e.g. portrait file, email SMTP settings, live URLs for Refixx/AURA/BookNest).
