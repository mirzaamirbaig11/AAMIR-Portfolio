"""Public-facing routes."""
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    render_template,
    request,
    send_from_directory,
    url_for,
)

from app.extensions import db, limiter
from app.forms.admin import WebsiteSettingsForm
from app.models.inquiries import Inquiry
from app.models.projects import Project, ProjectCategory
from app.models.services import Service
from app.models.settings import ProfileSettings, SocialLink, WebsiteSettings
from app.models.skills import Skill, SkillCategory
from app.services.mail import send_inquiry_email
from app.services.urls import is_safe_url
from app.services.whatsapp import whatsapp_link

from ..forms.public import ContactForm

public_bp = Blueprint("public", __name__, template_folder="templates")


def _get_settings():
    profile = db.session.execute(db.select(ProfileSettings)).scalar_one_or_none()
    settings = db.session.execute(db.select(WebsiteSettings).where(WebsiteSettings.id == 1)).scalar_one_or_none()
    return profile, settings or WebsiteSettings()


@public_bp.route("/")
def index():
    from app.models.services import Service as Svc
    from app.models.skills import Skill as Skl
    from app.models.services import Service
    profile, settings = _get_settings()

    published_projects = (
        db.session.execute(
            db.select(Project)
            .where(Project.is_published == True)
            .order_by(Project.display_order.asc(), Project.id.asc())
        )
        .scalars()
        .all()
    )
    featured_projects = [p for p in published_projects if p.is_featured][:3]

    published_skills = db.session.execute(
        db.select(Skill).where(Skill.is_published == True).order_by(Skill.display_order)
    ).scalars().all()

    hero_skills = [s for s in published_skills if s.show_in_hero]

    published_services = db.session.execute(
        db.select(Service).where(Service.is_published == True).order_by(Service.display_order).limit(3)
    ).scalars().all()

    social_links = db.session.execute(
        db.select(SocialLink).where(SocialLink.is_active == True).order_by(SocialLink.display_order)
    ).scalars().all()

    stats = {
        "projects": len(published_projects),
        "skills": len(published_skills),
    }

    return render_template(
        "public/index.html",
        featured_projects=featured_projects,
        hero_skills=hero_skills,
        all_skills=published_skills,
        services=published_services,
        settings=settings,
        profile=profile,
        stats=stats,
        social_links=social_links,
    )


@public_bp.route("/services")
def services():
    services_list = db.session.execute(
        db.select(Service).where(Service.is_published == True).order_by(Service.display_order)
    ).scalars().all()

    profile, settings = _get_settings()
    social_links = db.session.execute(
        db.select(SocialLink).where(SocialLink.is_active == True).order_by(SocialLink.display_order)
    ).scalars().all()

    return render_template(
        "public/services.html",
        services=services_list,
        settings=settings,
        profile=profile,
        social_links=social_links,
    )


@public_bp.route("/projects")
def projects():
    category_filter = request.args.get("category", "")
    query = db.select(Project).where(Project.is_published == True)

    categories = db.session.execute(
        db.select(ProjectCategory).order_by(ProjectCategory.display_order)
    ).scalars().all()

    if category_filter:
        cat = db.session.execute(
            db.select(ProjectCategory).where(ProjectCategory.slug == category_filter)
        ).scalar_one_or_none()
        if cat:
            query = query.where(Project.category_id == cat.id)

    query = query.order_by(Project.display_order.desc())
    projects_list = db.session.execute(query).scalars().all()

    profile, settings = _get_settings()
    social_links = db.session.execute(
        db.select(SocialLink).where(SocialLink.is_active == True).order_by(SocialLink.display_order)
    ).scalars().all()

    return render_template(
        "public/projects.html",
        projects=projects_list,
        categories=categories,
        selected_category=category_filter,
        settings=settings,
        profile=profile,
        social_links=social_links,
    )


@public_bp.route("/projects/<slug>")
def project_detail(slug):
    project = db.session.execute(
        db.select(Project).where(Project.slug == slug, Project.is_published == True)
    ).scalar_one_or_none()

    if not project:
        abort(404)

    # Get prev/next projects in same category
    if project.category:
        prev_project = db.session.execute(
            db.select(Project)
            .where(Project.category_id == project.category.id, Project.slug != project.slug)
            .order_by(Project.display_order.asc())
            .limit(1)
        ).scalar_one_or_none()

        next_project = db.session.execute(
            db.select(Project)
            .where(Project.category_id == project.category.id, Project.slug != project.slug)
            .order_by(Project.display_order.desc())
            .limit(1)
        ).scalar_one_or_none()
    else:
        prev_project = next_project = None

    # Manual previous/next logic
    all_projects = db.session.execute(
        db.select(Project).where(Project.is_published == True).order_by(Project.display_order)
    ).scalars().all()

    idx = next((i for i, p in enumerate(all_projects) if p.slug == project.slug), None)
    prev_project = all_projects[idx - 1] if idx and idx > 0 else None
    next_project = all_projects[idx + 1] if idx is not None and idx < len(all_projects) - 1 else None

    profile, settings = _get_settings()
    social_links = db.session.execute(
        db.select(SocialLink).where(SocialLink.is_active == True).order_by(SocialLink.display_order)
    ).scalars().all()

    return render_template(
        "public/project_detail.html",
        project=project,
        prev_project=prev_project,
        next_project=next_project,
        settings=settings,
        profile=profile,
        social_links=social_links,
    )


@public_bp.route("/about")
def about():
    profile, settings = _get_settings()
    social_links = db.session.execute(
        db.select(SocialLink).where(SocialLink.is_active == True).order_by(SocialLink.display_order)
    ).scalars().all()

    skill_categories = db.session.execute(
        db.select(SkillCategory).order_by(SkillCategory.display_order)
    ).scalars().all()

    skills_data = {}
    for cat in skill_categories:
        skills = db.session.execute(
            db.select(Skill)
            .where(Skill.category_id == cat.id, Skill.is_published == True)
            .order_by(Skill.display_order)
        ).scalars().all()
        skills_data[cat.name] = skills

    return render_template(
        "public/about.html",
        profile=profile,
        settings=settings,
        social_links=social_links,
        skills_data=skills_data,
    )


@public_bp.route("/contact")
@public_bp.route("/hire-me")
@limiter.limit("5 per hour", methods=["POST"])
def contact():
    from app.forms.public import ContactForm

    form = ContactForm()
    services = db.session.execute(
        db.select(Service).where(Service.is_published == True).order_by(Service.display_order)
    ).scalars().all()
    form.service.choices = [("", "Select a service")] + [(s.title, s.title) for s in services]

    service_slug = request.args.get("service")
    if service_slug:
        svc = db.session.execute(
            db.select(Service).where(Service.slug == service_slug)
        ).scalar_one_or_none()
        if svc:
            form.service.data = svc.title

    profile, settings = _get_settings()
    social_links = db.session.execute(
        db.select(SocialLink).where(SocialLink.is_active == True).order_by(SocialLink.display_order)
    ).scalars().all()

    submitted = False
    inquiry = None

    if request.method == "POST" and form.validate_on_submit():
        if form.honeypot.data:
            abort(400)  # Bot detected

        ip = request.headers.get("X-Forwarded-For", request.remote_addr)
        # Hash IP for privacy
        import hashlib
        ip_hash = hashlib.sha256(ip.encode()).hexdigest()[:16]

        inquiry = Inquiry(
            full_name=form.full_name.data.strip(),
            email=form.email.data.strip(),
            phone=form.phone.data.strip() or None,
            service=form.service.data,
            budget=form.budget.data or None,
            description=form.description.data.strip(),
            ip_hash=ip_hash,
        )
        db.session.add(inquiry)
        db.session.commit()

        # Try to send email
        try:
            send_inquiry_email(inquiry)
        except Exception:
            pass

        submitted = True

    return render_template(
        "public/contact.html",
        form=form,
        settings=settings,
        profile=profile,
        social_links=social_links,
        submitted=submitted,
        inquiry=inquiry,
    )


@public_bp.route("/sitemap.xml")
def sitemap():
    projects = db.session.execute(
        db.select(Project).where(Project.is_published == True).order_by(Project.updated_at.desc())
    ).scalars().all()

    lastmod = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>']
    xml_parts.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')

    base_url = request.host_url.rstrip("/")

    # Important pages
    for path in ["/", "/services", "/projects", "/about", "/contact"]:
        xml_parts.append(f"<url><loc>{base_url}{path}</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>")

    # Project pages
    for proj in projects:
        xml_parts.append(
            f'<url><loc>{base_url}/projects/{proj.slug}</loc>'
            f'<lastmod>{proj.updated_at.strftime("%Y-%m-%d")}</lastmod>'
            f'<priority>0.7</priority></url>'
        )

    xml_parts.append("</urlset>")

    return "\n".join(xml_parts), 200, {"Content-Type": "application/xml"}


@public_bp.route("/robots.txt")
def robots():
    return "User-agent: *\nDisallow: /admin/", 200, {"Content-Type": "text/plain"}