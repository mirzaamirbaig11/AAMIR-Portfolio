#!/usr/bin/env python
"""
Export the public website as a static site for Netlify.

    python export_static.py                       # writes ./dist
    python export_static.py https://aamir.dev     # use your real domain in sitemap/links

Then drag the "dist" folder onto https://app.netlify.com/drop
(or upload it to your Netlify site's "Deploys" page).

The admin panel is NOT exported: edit content on your laptop, run this again, upload again.
The contact form is converted to a Netlify Form (messages show in Netlify > Forms).
"""
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
SITE_URL = (sys.argv[1] if len(sys.argv) > 1 else os.getenv("SITE_URL", "https://aamir-portfolio.netlify.app")).rstrip("/")

os.environ.setdefault("FLASK_ENV", "production")
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models.projects import Project  # noqa: E402
from app.models.services import Service  # noqa: E402
import json  # noqa: E402

app = create_app()
app.config["WTF_CSRF_ENABLED"] = False
app.config["RATELIMIT_ENABLED"] = False


def save(rel_path: str, content: bytes) -> None:
    target = OUT / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    print(f"  wrote {rel_path}")


def netlify_contact_form(html: str, service_map: dict) -> str:
    """Turn the Flask contact form into a Netlify Form."""
    html = re.sub(
        r'<form id="contact-form"[^>]*>',
        '<form id="contact-form" name="contact" method="POST" action="/thanks/" '
        'data-netlify="true" netlify-honeypot="honeypot" data-validate>'
        '<input type="hidden" name="form-name" value="contact">',
        html,
        count=1,
    )
    # CSRF token is meaningless on a static site
    html = re.sub(r'<input[^>]*name="csrf_token"[^>]*>', "", html)
    # "Get a Quote" links use /contact?service=<slug>: preselect that service in the browser
    script = (
        "<script>(function(){var m=" + json.dumps(service_map) + ";"
        "var s=new URLSearchParams(location.search).get('service');"
        "var sel=document.getElementById('service');"
        "if(s&&m[s]&&sel){sel.value=m[s];}})();</script>"
    )
    return html.replace("</body>", script + "</body>", 1)


def thanks_page(contact_html: str, whatsapp_url: str) -> str:
    """Build /thanks/ from the contact page: same layout, form replaced by a success panel."""
    panel = f'''
            <div class="contact-form-wrapper">
                <div class="form-success" style="padding:48px 36px;text-align:center;">
                    <div class="form-success-icon" style="margin:0 auto 18px;">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>
                    </div>
                    <h2 class="form-success-title">Message Sent!</h2>
                    <p class="form-success-desc">Thanks for reaching out. I'll get back to you as soon as possible.</p>
                    <p class="form-success-desc">Want a faster reply? Message me on WhatsApp too.</p>
                    <a href="{whatsapp_url}" target="_blank" rel="noopener noreferrer" class="ct-wa-btn" style="margin-top:12px;">Chat on WhatsApp</a>
                </div>
            </div>'''
    start = contact_html.find('<div class="contact-form-wrapper">')
    end = contact_html.find("</form>", start)
    if start == -1 or end == -1:
        return contact_html
    end = contact_html.find("</div>", end) + len("</div>")
    html = contact_html[:start] + panel + contact_html[end:]
    return html.replace("<title>Contact | AAMIR°</title>", "<title>Message sent | AAMIR°</title>")


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    client = app.test_client()
    with app.app_context():
        slugs = [p.slug for p in db.session.execute(
            db.select(Project).where(Project.is_published == True)  # noqa: E712
        ).scalars()]
        service_map = {s.slug: s.title for s in db.session.execute(db.select(Service)).scalars()}

    pages = {
        "/": "index.html",
        "/services": "services/index.html",
        "/projects": "projects/index.html",
        "/about": "about/index.html",
        "/contact": "contact/index.html",
    }
    for slug in slugs:
        pages[f"/projects/{slug}"] = f"projects/{slug}/index.html"

    print(f"Exporting to {OUT} (site url: {SITE_URL})")
    contact_html = ""
    for url, rel in pages.items():
        resp = client.get(url, base_url=SITE_URL)
        if resp.status_code != 200:
            print(f"  !! {url} returned {resp.status_code}, skipped")
            continue
        html = resp.get_data(as_text=True)
        if url == "/contact":
            html = netlify_contact_form(html, service_map)
            contact_html = html
        save(rel, html.encode("utf-8"))

    # thanks page shown after the contact form is sent
    wa = re.search(r'href="(https://wa\.me/[^"]+)"', contact_html)
    save("thanks/index.html", thanks_page(contact_html, wa.group(1) if wa else "https://wa.me/").encode("utf-8"))

    # 404 page
    resp = client.get("/this-page-does-not-exist", base_url=SITE_URL)
    save("404.html", resp.get_data())

    # SEO files
    for url, rel in {"/sitemap.xml": "sitemap.xml", "/robots.txt": "robots.txt"}.items():
        resp = client.get(url, base_url=SITE_URL)
        if resp.status_code == 200:
            save(rel, resp.get_data())

    # static assets (css, js, images) — uploads folder too, in case admin uploaded files
    shutil.copytree(ROOT / "app" / "static", OUT / "static",
                    ignore=shutil.ignore_patterns("__pycache__", "*.py"))
    print("  copied static/")

    # Netlify settings: /hire-me -> /contact, nice URLs, cache static files
    save("_redirects", b"/hire-me   /contact/   301\n")
    save("_headers", (
        b"/static/*\n  Cache-Control: public, max-age=604800\n"
        b"/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
        b"  X-Frame-Options: DENY\n"
    ))
    print(f"\nDone. Upload the folder: {OUT}")


if __name__ == "__main__":
    main()
