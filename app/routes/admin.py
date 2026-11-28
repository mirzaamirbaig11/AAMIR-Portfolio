"""Admin dashboard routes."""
from functools import wraps

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from app.extensions import db, limiter, login_manager
from app.forms.admin import (
    ProjectForm,
    ServiceForm,
    SkillCategoryForm,
    SkillForm,
    WebsiteSettingsForm,
)
from app.models.admin import AdminUser
from app.models.projects import Project, ProjectCategory, ProjectImage, Technology, project_technologies
from app.models.services import Service
from app.models.settings import ProfileSettings, SocialLink, WebsiteSettings
from app.models.skills import Skill, SkillCategory
from app.models.inquiries import Inquiry
from app.services.slug import slugify, unique_slug
from app.services.urls import is_safe_url

admin_bp = Blueprint("admin", __name__, template_folder="templates/admin")


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not "user_id" in session:
            return redirect(url_for("admin.login"))
        user = db.session.get(AdminUser, session["user_id"])
        if not user or not user.is_active or user.is_locked():
            session.pop("user_id", None)
            if user and user.is_locked():
                flash("Account locked due to too many failed attempts.", "error")
            return redirect(url_for("admin.login"))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute")
def login():
    from app.forms.public import AdminLoginForm
    form = AdminLoginForm()

    if form.validate_on_submit():
        user = db.session.execute(
            db.select(AdminUser).where(AdminUser.email == form.email.data.strip())
        ).scalar_one_or_none()

        if user and user.check_password(form.password.data):
            if user.is_locked():
                flash("Account is temporarily locked. Please try again later.", "error")
                return render_template("admin/login.html", form=form)

            user.reset_failed_attempts()
            user.last_login_at = db.func.now()
            db.session.commit()

            session["user_id"] = str(user.id)
            flash("Logged in successfully.", "success")
            return redirect(url_for("admin.dashboard"))
        else:
            if user:
                user.register_failed_attempt()
                db.session.commit()
            flash("Invalid email or password.", "error")
            return render_template("admin/login.html", form=form)

    return render_template("admin/login.html", form=form)


@admin_bp.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("Logged out successfully.", "success")
    return redirect(url_for("public.index"))


from sqlalchemy import func

@admin_bp.route("/")
@login_required
def dashboard():
    # Stats
    project_count = db.session.scalar(db.select(func.count()).select_from(Project).where(Project.is_published == True))
    skill_count = db.session.scalar(db.select(func.count()).select_from(Skill).where(Skill.is_published == True))
    service_count = db.session.scalar(db.select(func.count()).select_from(Service).where(Service.is_published == True))
    new_inquiries = db.session.execute(
        db.select(Inquiry).where(Inquiry.status == "new").order_by(Inquiry.created_at.desc()).limit(5)
    ).scalars().all()

    recent_items = []
    for model in [Project, Skill, Service]:
        items = db.session.execute(
            db.select(model).order_by(model.updated_at.desc()).limit(3)
        ).scalars().all()
        for item in items:
            recent_items.append({"model": model.__name__, "item": item})

    recent_items.sort(key=lambda x: x["item"].updated_at, reverse=True)
    recent_items = recent_items[:5]

    return render_template("admin/dashboard.html",
        project_count=project_count,
        skill_count=skill_count,
        service_count=service_count,
        new_inquiries=new_inquiries,
        recent_items=recent_items,
    )


# ---------------------------------------------------------------------------
# Projects CRUD
# ---------------------------------------------------------------------------

@admin_bp.route("/projects")
@login_required
def projects_list():
    search = request.args.get("search", "")
    category = request.args.get("category", "")
    status = request.args.get("status", "")

    query = db.select(Project)

    if search:
        query = query.where(Project.name.ilike(f"%{search}%"))
    if category:
        query = query.where(Project.category_id == int(category))
    if status == "published":
        query = query.where(Project.is_published == True)
    elif status == "draft":
        query = query.where(Project.is_published == False)

    query = query.order_by(Project.display_order.asc())
    projects = db.session.execute(query).scalars().all()

    categories = db.session.execute(
        db.select(ProjectCategory).order_by(ProjectCategory.display_order)
    ).scalars().all()

    return render_template("admin/projects/list.html", projects=projects, categories=categories)


@admin_bp.route("/projects/new", methods=["GET", "POST"])
@admin_bp.route("/projects/<int:id>/edit", methods=["GET", "POST"])
@login_required
def project_edit(id=None):
    form = ProjectForm()

    # Pre-populate category choices
    categories = db.session.execute(
        db.select(ProjectCategory).order_by(ProjectCategory.display_order)
    ).scalars().all()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    # Pre-populate technology choices
    technologies = db.session.execute(
        db.select(Technology).order_by(Technology.name)
    ).scalars().all()

    project = None
    if id:
        project = db.session.get(Project, id)
        if not project:
            abort(404)
        if request.method == "POST":
            form.populate_obj(project)
        else:
            form.name.data = project.name
            form.slug.data = project.slug
            form.short_description.data = project.short_description
            form.long_description.data = project.long_description
            form.features.data = project.features
            form.category_id.data = project.category_id
            form.live_url.data = project.live_url
            form.demo_url.data = project.demo_url
            form.github_url.data = project.github_url
            form.thumbnail.data = project.thumbnail_path
            form.card_color.data = project.card_color
            form.is_concept.data = project.is_concept
            form.is_featured.data = project.is_featured
            form.is_published.data = project.is_published
            form.display_order.data = project.display_order

    if request.method == "POST" and form.validate_on_submit():
        if not project:
            project = Project()

        project.name = form.name.data
        project.slug = form.slug.data or slugify(form.name.data)
        # Ensure unique slug
        existing = db.session.execute(
            db.select(Project).where(Project.slug == project.slug)
        ).scalar_one_or_none()
        if existing and existing.id != project.id:
            project.slug = unique_slug(project.name, Project)

        project.short_description = form.short_description.data
        project.long_description = form.long_description.data
        project.features = form.features.data
        project.category_id = form.category_id.data or None
        project.live_url = form.live_url.data or None
        project.demo_url = form.demo_url.data or None
        project.github_url = form.github_url.data or None
        project.thumbnail_path = form.thumbnail.data or None
        project.card_color = form.card_color.data or "#4A90E2"
        project.is_concept = form.is_concept.data
        project.is_featured = form.is_featured.data
        project.is_published = form.is_published.data
        project.display_order = form.display_order.data or 0

        if not project.created_at:
            project.created_at = db.func.now()
        project.updated_at = db.func.now()

        db.session.add(project)
        db.session.commit()

        flash("Project saved!", "success")
        return redirect(url_for("admin.project_edit", id=project.id))

    return render_template("admin/projects/edit.html", form=form, project=project)


@admin_bp.route("/projects/<int:id>/toggle-publish", methods=["POST"])
@login_required
def project_toggle_publish(id):
    project = db.session.get(Project, id)
    if not project:
        abort(404)
    project.is_published = not project.is_published
    project.updated_at = db.func.now()
    db.session.commit()
    flash(f"Project {'published' if project.is_published else 'unpublished'}.", "success")
    return redirect(url_for("admin.projects_list"))


@admin_bp.route("/projects/<int:id>/delete", methods=["POST"])
@login_required
def project_delete(id):
    project = db.session.get(Project, id)
    if not project:
        abort(404)
    db.session.delete(project)
    db.session.commit()
    flash("Project deleted.", "success")
    return redirect(url_for("admin.projects_list"))


@admin_bp.route("/projects/<int:id>/images", methods=["GET", "POST"])
@login_required
def project_images(id):
    project = db.session.get(Project, id)
    if not project:
        abort(404)

    images = db.session.execute(
        db.select(ProjectImage).where(ProjectImage.project_id == id).order_by(ProjectImage.display_order)
    ).scalars().all()

    if request.method == "POST":
        image_path = request.form.get("image_path")
        caption = request.form.get("caption", "")
        display_order = int(request.form.get("display_order", len(images)))

        img = ProjectImage(
            project_id=id,
            image_path=image_path,
            caption=caption,
            display_order=display_order,
        )
        db.session.add(img)
        db.session.commit()
        flash("Screenshot added.", "success")

    return render_template("admin/projects/images.html", project=project, images=images)


@admin_bp.route("/projects/<int:pid>/images/<int:iid>/delete", methods=["POST"])
@login_required
def project_image_delete(pid, iid):
    img = db.session.get(ProjectImage, iid)
    if not img or img.project_id != pid:
        abort(404)
    db.session.delete(img)
    db.session.commit()
    flash("Screenshot deleted.", "success")
    return redirect(url_for("admin.project_images", id=pid))


# ---------------------------------------------------------------------------
# Skills CRUD
# ---------------------------------------------------------------------------

@admin_bp.route("/skills")
@login_required
def skills_list():
    skills = db.session.execute(
        db.select(Skill).order_by(Skill.display_order)
    ).scalars().all()
    categories = db.session.execute(
        db.select(SkillCategory).order_by(SkillCategory.display_order)
    ).scalars().all()
    return render_template("admin/skills/list.html", skills=skills, categories=categories)


@admin_bp.route("/skills/new", methods=["GET", "POST"])
@admin_bp.route("/skills/<int:id>/edit", methods=["GET", "POST"])
@login_required
def skill_edit(id=None):
    form = SkillForm()

    categories = db.session.execute(
        db.select(SkillCategory).order_by(SkillCategory.display_order)
    ).scalars().all()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    skill = None
    if id:
        skill = db.session.get(Skill, id)
        if not skill:
            abort(404)
        if request.method == "POST":
            form.populate_obj(skill)
        else:
            form.name.data = skill.name
            form.category_id.data = skill.category_id
            form.icon_key.data = skill.icon_key
            form.icon_path.data = skill.icon_path
            form.proficiency.data = skill.proficiency
            form.show_in_hero.data = skill.show_in_hero
            form.is_published.data = skill.is_published
            form.display_order.data = skill.display_order

    if request.method == "POST" and form.validate_on_submit():
        if not skill:
            skill = Skill()

        skill.name = form.name.data
        skill.category_id = form.category_id.data
        skill.icon_key = form.icon_key.data or None
        skill.icon_path = form.icon_path.data or None
        skill.proficiency = form.proficiency.data
        skill.show_in_hero = form.show_in_hero.data
        skill.is_published = form.is_published.data
        skill.display_order = form.display_order.data or 0

        if not skill.created_at:
            skill.created_at = db.func.now()
        skill.updated_at = db.func.now()

        db.session.add(skill)
        db.session.commit()

        flash("Skill saved!", "success")
        return redirect(url_for("admin.skill_edit", id=skill.id))

    return render_template("admin/skills/edit.html", form=form, skill=skill)


@admin_bp.route("/skills/categories")
@login_required
def skill_categories_list():
    categories = db.session.execute(
        db.select(SkillCategory).order_by(SkillCategory.display_order)
    ).scalars().all()
    return render_template("admin/skills/categories.html", categories=categories)


@admin_bp.route("/skills/categories/new", methods=["GET", "POST"])
@admin_bp.route("/skills/categories/<int:id>/edit", methods=["GET", "POST"])
@login_required
def skill_category_edit(id=None):
    form = SkillCategoryForm()

    category = None
    if id:
        category = db.session.get(SkillCategory, id)
        if not category:
            abort(404)
        if request.method == "POST":
            form.populate_obj(category)
        else:
            form.name.data = category.name
            form.display_order.data = category.display_order

    if request.method == "POST" and form.validate_on_submit():
        if not category:
            category = SkillCategory()

        category.name = form.name.data
        category.display_order = form.display_order.data or 0

        if not category.created_at:
            category.created_at = db.func.now()
        category.updated_at = db.func.now()

        db.session.add(category)
        db.session.commit()

        flash("Category saved!", "success")
        return redirect(url_for("admin.skill_category_edit", id=category.id))

    return render_template("admin/skills/category_edit.html", form=form, category=category)


@admin_bp.route("/skills/categories/<int:id>/delete", methods=["POST"])
@login_required
def skill_category_delete(id):
    category = db.session.get(SkillCategory, id)
    if not category:
        abort(404)
    db.session.delete(category)
    db.session.commit()
    flash("Category deleted.", "success")
    return redirect(url_for("admin.skill_categories_list"))


@admin_bp.route("/skills/<int:id>/delete", methods=["POST"])
@login_required
def skill_delete(id):
    skill = db.session.get(Skill, id)
    if not skill:
        abort(404)
    db.session.delete(skill)
    db.session.commit()
    flash("Skill deleted.", "success")
    return redirect(url_for("admin.skills_list"))


# ---------------------------------------------------------------------------
# Services CRUD
# ---------------------------------------------------------------------------

@admin_bp.route("/services")
@login_required
def services_list():
    services = db.session.execute(
        db.select(Service).order_by(Service.display_order)
    ).scalars().all()
    return render_template("admin/services/list.html", services=services)


@admin_bp.route("/services/new", methods=["GET", "POST"])
@admin_bp.route("/services/<int:id>/edit", methods=["GET", "POST"])
@login_required
def service_edit(id=None):
    form = ServiceForm()

    service = None
    if id:
        service = db.session.get(Service, id)
        if not service:
            abort(404)
        if request.method == "POST":
            form.populate_obj(service)
        else:
            form.title.data = service.title
            form.slug.data = service.slug
            form.description.data = service.description
            form.icon_key.data = service.icon_key
            form.features.data = service.features
            form.image_path.data = service.image_path
            form.is_published.data = service.is_published
            form.display_order.data = service.display_order

    if request.method == "POST" and form.validate_on_submit():
        if not service:
            service = Service()

        service.title = form.title.data
        service.slug = form.slug.data or slugify(form.title.data)
        service.description = form.description.data
        service.icon_key = form.icon_key.data or None
        service.features = form.features.data
        service.image_path = form.image_path.data or None
        service.is_published = form.is_published.data
        service.display_order = form.display_order.data or 0

        if not service.created_at:
            service.created_at = db.func.now()
        service.updated_at = db.func.now()

        db.session.add(service)
        db.session.commit()

        flash("Service saved!", "success")
        return redirect(url_for("admin.service_edit", id=service.id))

    return render_template("admin/services/edit.html", form=form, service=service)


@admin_bp.route("/services/<int:id>/delete", methods=["POST"])
@login_required
def service_delete(id):
    service = db.session.get(Service, id)
    if not service:
        abort(404)
    db.session.delete(service)
    db.session.commit()
    flash("Service deleted.", "success")
    return redirect(url_for("admin.services_list"))


# ---------------------------------------------------------------------------
# Inquiries
# ---------------------------------------------------------------------------

@admin_bp.route("/inquiries")
@login_required
def inquiries_list():
    status = request.args.get("status", "")
    sort = request.args.get("sort", "newest")

    query = db.select(Inquiry)
    if status:
        query = query.where(Inquiry.status == status)
    if sort == "newest":
        query = query.order_by(Inquiry.created_at.desc())
    elif sort == "oldest":
        query = query.order_by(Inquiry.created_at.asc())

    inquiries = db.session.execute(query).scalars().all()

    return render_template("admin/inquiries/list.html", inquiries=inquiries)


@admin_bp.route("/inquiries/<int:id>")
@login_required
def inquiry_detail(id):
    inquiry = db.session.get(Inquiry, id)
    if not inquiry:
        abort(404)
    return render_template("admin/inquiries/detail.html", inquiry=inquiry)


@admin_bp.route("/inquiries/<int:id>/update", methods=["POST"])
@login_required
def inquiry_update(id):
    inquiry = db.session.get(Inquiry, id)
    if not inquiry:
        abort(404)
    inquiry.status = request.form.get("status", "new")
    inquiry.updated_at = db.func.now()
    db.session.commit()
    flash("Inquiry updated.", "success")
    return redirect(url_for("admin.inquiry_detail", id=id))


@admin_bp.route("/inquiries/<int:id>/delete", methods=["POST"])
@login_required
def inquiry_delete(id):
    inquiry = db.session.get(Inquiry, id)
    if not inquiry:
        abort(404)
    db.session.delete(inquiry)
    db.session.commit()
    flash("Inquiry deleted.", "success")
    return redirect(url_for("admin.inquiries_list"))


# ---------------------------------------------------------------------------
# Profile & Settings
# ---------------------------------------------------------------------------

@admin_bp.route("/profile")
@login_required
def profile_settings():
    profile = db.session.execute(
        db.select(ProfileSettings).where(ProfileSettings.id == 1)
    ).scalar_one_or_none()

    return render_template("admin/settings/profile.html", profile=profile)


@admin_bp.route("/profile/update", methods=["POST"])
@login_required
def profile_update():
    profile = db.session.execute(
        db.select(ProfileSettings).where(ProfileSettings.id == 1)
    ).scalar_one_or_none()

    if not profile:
        profile = ProfileSettings()
        db.session.add(profile)

    profile.name = request.form.get("name")
    profile.designation = request.form.get("designation")
    profile.hero_badge_text = request.form.get("hero_badge_text") or None
    profile.hero_heading = request.form.get("hero_heading")
    profile.hero_description = request.form.get("hero_description") or None
    profile.about_title = request.form.get("about_title")
    profile.about_intro = request.form.get("about_intro")
    profile.about_body = request.form.get("about_body") or None
    profile.approach_text = request.form.get("approach_text") or None
    profile.portrait_path = request.form.get("portrait_path") or None

    if not profile.created_at:
        profile.created_at = db.func.now()
    profile.updated_at = db.func.now()

    db.session.commit()

    flash("Profile saved!", "success")
    return redirect(url_for("admin.profile_settings"))


@admin_bp.route("/settings")
@login_required
def website_settings():
    settings = db.session.execute(
        db.select(WebsiteSettings).where(WebsiteSettings.id == 1)
    ).scalar_one_or_none()

    if not settings:
        settings = WebsiteSettings()
        db.session.add(settings)
        db.session.commit()

    form = WebsiteSettingsForm(obj=settings)

    return render_template("admin/settings/website.html", settings=settings, form=form)


@admin_bp.route("/settings/update", methods=["POST"])
@login_required
def settings_update():
    settings = db.session.execute(
        db.select(WebsiteSettings).where(WebsiteSettings.id == 1)
    ).scalar_one_or_none()

    if not settings:
        settings = WebsiteSettings()
        db.session.add(settings)

    settings.site_title = request.form.get("site_title")
    settings.meta_description = request.form.get("meta_description")
    settings.footer_text = request.form.get("footer_text")
    settings.contact_email = request.form.get("contact_email") or None
    settings.contact_phone = request.form.get("contact_phone") or None
    settings.copyright_year = int(request.form.get("copyright_year", 2026))

    settings.updated_at = db.func.now()
    db.session.commit()

    flash("Settings saved!", "success")
    return redirect(url_for("admin.website_settings"))


@admin_bp.route("/social-links")
@login_required
def social_links():
    links = db.session.execute(
        db.select(SocialLink).order_by(SocialLink.display_order)
    ).scalars().all()
    return render_template("admin/social_links/list.html", links=links)


@admin_bp.route("/social-links/new", methods=["GET", "POST"])
@admin_bp.route("/social-links/<int:id>/edit", methods=["GET", "POST"])
@login_required
def social_link_edit(id=None):
    from app.forms.admin import SocialLinkForm
    form = SocialLinkForm()

    link = None
    if id:
        link = db.session.get(SocialLink, id)
        if not link:
            abort(404)
        if request.method == "POST":
            form.populate_obj(link)
        else:
            form.platform.data = link.platform
            form.url.data = link.url
            form.display_order.data = link.display_order
            form.is_active.data = link.is_active
    else:
        # Default values for new link
        if request.method != "POST":
            form.display_order.data = 0
            form.is_active.data = True

    if request.method == "POST" and form.validate_on_submit():
        if not link:
            link = SocialLink()

        link.platform = form.platform.data
        link.url = form.url.data
        link.display_order = form.display_order.data or 0
        link.is_active = form.is_active.data

        if not link.created_at:
            link.created_at = db.func.now()
        link.updated_at = db.func.now()

        db.session.add(link)
        db.session.commit()

        flash("Social link saved!", "success")
        return redirect(url_for("admin.social_link_edit", id=link.id))

    return render_template("admin/social_links/edit.html", form=form, link=link)


@admin_bp.route("/social-links/<int:id>/toggle", methods=["POST"])
@login_required
def social_link_toggle(id):
    link = db.session.get(SocialLink, id)
    if not link:
        abort(404)
    link.is_active = not link.is_active
    link.updated_at = db.func.now()
    db.session.commit()
    flash("Social link updated.", "success")
    return redirect(url_for("admin.social_links"))


@admin_bp.route("/social-links/<int:id>/delete", methods=["POST"])
@login_required
def social_link_delete(id):
    link = db.session.get(SocialLink, id)
    if not link:
        abort(404)
    db.session.delete(link)
    db.session.commit()
    flash("Social link deleted.", "success")
    return redirect(url_for("admin.social_links"))