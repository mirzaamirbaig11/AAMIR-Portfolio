"""CLI commands for seeding and admin creation."""
import getpass
from datetime import datetime

import click
from flask.cli import with_appcontext
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.admin import AdminUser
from app.models.projects import Project, ProjectCategory, Technology, project_technologies
from app.models.skills import Skill, SkillCategory
from app.models.services import Service
from app.models.settings import ProfileSettings, SocialLink, WebsiteSettings


@click.command("create-admin")
@with_appcontext
def create_admin():
    """Create the first admin user."""
    email = input("Enter admin email: ").strip()
    if db.session.execute(db.select(AdminUser).where(AdminUser.email == email)).scalar_one_or_none():
        print(f"Admin with email {email} already exists.")
        return

    while True:
        password = getpass.getpass("Enter password (min 10 chars): ")
        confirm = getpass.getpass("Confirm password: ")
        if len(password) < 10:
            print("Password must be at least 10 characters.")
            continue
        if password != confirm:
            print("Passwords do not match.")
            continue
        break

    admin = AdminUser(email=email)
    admin.set_password(password)
    db.session.add(admin)
    try:
        db.session.commit()
        print(f"Admin created: {email}")
    except IntegrityError as e:
        db.session.rollback()
        print(f"Failed to create admin: {e}")


@click.command("seed")
@with_appcontext
def seed_database():
    """Seed the database with sample data."""
    click.echo("Seeding database...")

    # Categories
    categories = [
        ("Web Development", "web-development"),
        ("Mobile Apps", "mobile-apps"),
        ("Concepts", "concepts"),
    ]
    for name, slug in categories:
        if not db.session.execute(db.select(ProjectCategory).where(ProjectCategory.slug == slug)).scalar_one_or_none():
            cat = ProjectCategory(name=name, slug=slug)
            db.session.add(cat)

    # Technology tags
    techs = ["Python", "JavaScript", "TypeScript", "SQL", "Flask",
             "PostgreSQL", "React", "Next.js", "HTML/CSS", "Git/GitHub",
             "React Native", "Expo", "FastAPI"]
    tech_objs = {}
    for t in techs:
        existing = db.session.execute(db.select(Technology).where(Technology.name == t)).scalar_one_or_none()
        if existing:
            tech_objs[t] = existing
        else:
            obj = Technology(name=t)
            db.session.add(obj)
            db.session.flush()
            tech_objs[t] = obj

    # Projects
    projects_data = [
        {
            "name": "Refixx App",
            "slug": "refixx-app",
            "thumbnail_path": "images/projects/refixx-app.jpg",
            "short_description": "Home-services booking app with a customer app and a Partner app for professionals.",
            "long_description": "Refixx is a home-services marketplace for Delhi with two mobile apps: a customer app for booking services and a Partner app for service professionals, both backed by one shared API and an admin dashboard. Customers sign in with their phone number (OTP), pick a service and slot, and pay online or in cash. New bookings go automatically to nearby partners with the matching skill, and the first partner to accept gets the job. Start and end job OTPs confirm the work, and customers see the assigned partner's photo, name and rating. Both apps support 12 Indian languages.",
            "features": 'Customer app + Partner app (Android & iOS)\nPhone number + OTP login\nService & time-slot booking\nAuto-assign to nearby partners with the matching skill (first to accept)\nStart / end job OTP verification\nPartner card with photo, rating and call button\nOnline payment (Razorpay) or cash\nSound + push alerts for new jobs\n12 Indian languages\nAdmin dashboard for services, prices, partners and bookings',
            "category_slug": "mobile-apps",
            "is_featured": True,
            "technologies": ["React Native", "Expo", "FastAPI", "PostgreSQL"],
            "card_color": "#4F46E5"
        },
        {
            "name": "Refixx Website & Admin",
            "slug": "refixx-home-services",
            "thumbnail_path": "images/projects/refixx-home-services.jpg",
            "short_description": "Public website and admin dashboard for the Refixx home-services platform.",
            "long_description": 'The web side of Refixx: the public website at refixx.in and the admin dashboard used to run the platform — managing services and prices, verifying partners, controlling which areas are live and tracking bookings. It shares one FastAPI + PostgreSQL backend with the Refixx mobile apps.',
            "features": 'Public website (refixx.in)\nAdmin dashboard\nService & price management\nPartner document verification\nArea-by-area service control\nBooking management',
            "category_slug": "web-development",
            "is_featured": False,
            "technologies": ["Python", "FastAPI", "PostgreSQL"],
            "card_color": "#FDD835",
            "live_url": "https://refixx.in"
        },
        {
            "name": "AURA Clothing Store",
            "slug": "aura-clothing-store",
            "thumbnail_path": "images/projects/aura-clothing-store.jpg",
            "short_description": "Modern e-commerce fashion platform.",
            "long_description": "An online clothing store built with modern web technologies. Features product browsing, shopping cart, Stripe PaymentIntent integration for payments, coupon codes, discount management, and customer reviews.",
            "features": "Product catalog browsing\nShopping cart & checkout\nStripe PaymentIntent integration\nCoupon code system\nCustomer reviews & ratings\nAdmin product management",
            "category_slug": "web-development",
            "is_featured": True,
            "technologies": ["Python", "Flask", "PostgreSQL", "Stripe API"],
            "card_color": "#9BE22B"
        },
        {
            "name": "BookNest",
            "slug": "booknest",
            "thumbnail_path": "images/projects/booknest.jpg",
            "short_description": "Modern book discovery and reading platform.",
            "long_description": "A contemporary platform for discovering books, tracking reading progress, and connecting with fellow readers. Features personalized recommendations, reading lists, and social features.",
            "features": "Book discovery engine\nReading progress tracking\nPersonalized recommendations\nSocial reading lists\nAuthor profiles",
            "category_slug": "web-development",
            "is_featured": True,
            "technologies": ["Python", "Flask", "PostgreSQL"],
            "card_color": "#4A90E2"
        },
        {
            "name": "Travel Website",
            "slug": "travel-website",
            "thumbnail_path": "images/projects/travel-website.jpg",
            "short_description": "Travel destination showcase.",
            "long_description": "A travel website showcasing destinations with beautiful photography, itineraries, and booking integration.",
            "features": "Destination showcases\nItinerary planning\nPhoto galleries\nBooking integration",
            "live_url": "https://travel.shiwansh.com",
            "category_slug": "web-development",
            "is_featured": False,
            "technologies": ["HTML/CSS", "JavaScript"],
            "card_color": "#FF6B6B"
        },
        {
            "name": "Real Estate Website",
            "slug": "real-estate-website",
            "thumbnail_path": "images/projects/real-estate-website.jpg",
            "short_description": "Property listing platform.",
            "long_description": "A real estate website for property listings with search, filters, and contact forms.",
            "features": "Property listings\nAdvanced search & filters\nContact forms\nImage galleries",
            "live_url": "https://rhrealestate.ssinterns.com",
            "category_slug": "web-development",
            "is_featured": False,
            "technologies": ["HTML/CSS", "JavaScript", "PHP"],
            "card_color": "#4ECDC4"
        },
        {
            "name": "Business Website Concept",
            "slug": "business-website-concept",
            "thumbnail_path": "images/projects/business-website-concept.jpg",
            "short_description": "Corporate business website design concept.",
            "long_description": "A modern corporate website design with clean aesthetics and professional layout.",
            "is_concept": True,
            "category_slug": "concepts",
            "is_featured": False,
            "technologies": ["HTML/CSS", "JavaScript"],
            "card_color": "#6C5CE7"
        },
        {
            "name": "Analytics Dashboard Concept",
            "slug": "analytics-dashboard-concept",
            "thumbnail_path": "images/projects/analytics-dashboard-concept.jpg",
            "short_description": "Data analytics dashboard UI concept.",
            "long_description": "An interactive analytics dashboard concept with charts, graphs, and KPI displays.",
            "is_concept": True,
            "category_slug": "concepts",
            "is_featured": False,
            "technologies": ["JavaScript", "React", "Chart.js"],
            "card_color": "#00B894"
        },
    ]

    for pdata in projects_data:
        slug = pdata.pop("slug")
        existing = db.session.execute(db.select(Project).where(Project.slug == slug)).scalar_one_or_none()
        if existing:
            continue

        cat_slug = pdata.pop("category_slug")
        tech_slugs = pdata.pop("technologies", [])
        category = db.session.execute(db.select(ProjectCategory).where(ProjectCategory.slug == cat_slug)).scalar_one_or_none()

        proj = Project(**pdata)
        proj.is_published = True
        proj.slug = slug
        if category:
            proj.category = category

        # Add technologies
        for tech_name in tech_slugs:
            tech = tech_objs.get(tech_name)
            if tech:
                proj.technologies.append(tech)

        db.session.add(proj)

    # Skills
    skill_categories = [
        ("Programming", "programming"),
        ("Frontend", "frontend"),
        ("Backend", "backend"),
        ("Database", "database"),
        ("Tools", "tools"),
    ]
    for name, slug in skill_categories:
        if not db.session.execute(db.select(SkillCategory).where(SkillCategory.slug == slug)).scalar_one_or_none():
            cat = SkillCategory(name=name, slug=slug)
            db.session.add(cat)
    db.session.flush()

    skills_data = [
        # Programming
        ("Python", "programming", "python", 90, True),
        ("JavaScript", "programming", "javascript", 85, True),
        ("TypeScript", "programming", "typescript", 80, True),
        ("SQL", "programming", None, 85, True),
        # Frontend
        ("HTML5", "frontend", "html5", 90, False),
        ("CSS3", "frontend", "css3", 90, False),
        ("React", "frontend", "react", 85, True),
        ("React Native", "frontend", "reactnative", 80, False),
        ("Next.js", "frontend", "nextjs", 85, True),
        # Backend
        ("Flask", "backend", "flask", 90, True),
        ("FastAPI", "backend", "fastapi", 80, False),
        ("REST APIs", "backend", "restapi", 85, False),
        # Database
        ("PostgreSQL", "database", "postgresql", 85, True),
        ("SQLAlchemy", "database", "sqlalchemy", 85, False),
        # Tools
        ("Git", "tools", "git", 90, True),
        ("GitHub", "tools", "github", 90, True),
        ("VS Code", "tools", "vscode", 85, False),
    ]

    skill_objs = {}
    for name, cat_slug, icon_key, proficiency, show_hero in skills_data:
        existing = db.session.execute(db.select(Skill).where(Skill.name == name)).scalar_one_or_none()
        if existing:
            continue

        cat = db.session.execute(db.select(SkillCategory).where(SkillCategory.slug == cat_slug)).scalar_one_or_none()
        if not cat:
            continue

        skill = Skill(name=name, category=cat, icon_key=icon_key, proficiency=proficiency, show_in_hero=show_hero, is_published=True)
        db.session.add(skill)
        skill_objs[name] = skill

    # Services
    SERVICE_FEATURES = {'website-development': 'Responsive on mobile, tablet and desktop\nFast, SEO-friendly pages\nContact form and WhatsApp button\nAdmin panel to update your content', 'mobile-app-development': 'Android and iOS from one codebase\nPhone number + OTP login\nPush notifications\nHelp publishing on the Play Store', 'ecommerce-development': 'Product catalogue, cart and checkout\nUPI / card payments or cash on delivery\nOrder and stock management\nCoupons and offers', 'ui-ux-design': 'Wireframes and clickable prototypes\nClean, consistent visual style\nMobile-first layouts\nDesigns ready for development', 'backend-api-development': 'REST APIs with Python (Flask / FastAPI)\nSecure login and user roles\nPayment and SMS integrations\nDeployment on a Linux server', 'database-design': 'PostgreSQL / SQLite setup\nMigrations as your app grows\nRegular backups\nAdmin views for your data', 'website-redesign': 'Modern, fresh look\nFaster loading\nMobile-friendly fixes\nYour content kept, design upgraded', 'custom-software': 'Internal tools and dashboards\nBooking and management systems\nAutomating repetitive work\nBuilt around your workflow'}
    SERVICE_ICONS = {'website-development': 'globe', 'mobile-app-development': 'smartphone', 'ecommerce-development': 'shopping-cart', 'ui-ux-design': 'pen-tool', 'backend-api-development': 'server', 'database-design': 'database', 'website-redesign': 'refresh-cw', 'custom-software': 'code'}
    services_data = [
        ("Website Development", "website-development", "Build custom websites tailored to your needs."),
        ("Mobile Application Development", "mobile-app-development", "Native and cross-platform mobile apps."),
        ("E-commerce Development", "ecommerce-development", "Online stores with secure payment integration."),
        ("UI/UX Design", "ui-ux-design", "Beautiful interfaces that users love."),
        ("Backend & API Development", "backend-api-development", "Scalable server-side solutions."),
        ("Database Design & Integration", "database-design", "Efficient data architecture."),
        ("Website Redesign", "website-redesign", "Modernize existing sites."),
        ("Custom Software Development", "custom-software", "Tailored software solutions."),
    ]

    for title, slug, desc in services_data:
        existing = db.session.execute(db.select(Service).where(Service.slug == slug)).scalar_one_or_none()
        if existing:
            continue

        service = Service(title=title, slug=slug, description=desc, icon_key=SERVICE_ICONS.get(slug), features=SERVICE_FEATURES.get(slug), is_published=True)
        db.session.add(service)

    # Social links
    social_data = [
        ("whatsapp", "https://wa.me/919117429345", 1),
        ("x", "https://x.com/AamirMi79551506", 2),
        ("github", "https://github.com/mirzaamirbaig11", 3),
        ("email", "mailto:mirzaamir9991@gmail.com", 4),
    ]

    for platform, url, order in social_data:
        existing = db.session.execute(db.select(SocialLink).where(SocialLink.platform == platform)).scalar_one_or_none()
        if not existing:
            link = SocialLink(platform=platform, url=url, display_order=order)
            db.session.add(link)

    # Settings
    profile = db.session.execute(db.select(ProfileSettings)).scalar_one_or_none()
    if not profile:
        profile = ProfileSettings(
            name="Aamir",
            designation="Full-Stack Developer",
            hero_heading="TURNING IDEAS INTO DIGITAL REALITY.",
            about_title="THE DEVELOPER BEHIND THE IDEAS.",
            about_intro="I'm Aamir, a developer passionate about building useful digital products, beautiful interfaces and powerful web experiences.",
            portrait_path="images/portrait.png"
        )
        db.session.add(profile)

    settings = db.session.execute(db.select(WebsiteSettings)).scalar_one_or_none()
    if not settings:
        settings = WebsiteSettings(
            site_title="AAMIR° — Freelance Developer",
            meta_description="Independent Full-Stack Developer specializing in modern web applications, mobile apps, and e-commerce solutions.",
            contact_email="mirzaamir9991@gmail.com",
            contact_phone="+91 9117429345",
            copyright_year=2026
        )
        db.session.add(settings)

    db.session.commit()
    click.echo("Database seeded successfully!")