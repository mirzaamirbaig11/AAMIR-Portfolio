from datetime import datetime, timezone

from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class ProfileSettings(db.Model):
    """Single-row settings table for profile/about content."""
    __tablename__ = "profile_settings"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)  # always 1
    name: db.Mapped[str] = db.mapped_column(db.String(100), default="Aamir")
    designation: db.Mapped[str] = db.mapped_column(db.String(200), default="Full-Stack Developer")
    hero_heading: db.Mapped[str] = db.mapped_column(db.Text, default="TURNING IDEAS INTO DIGITAL REALITY.")
    hero_description: db.Mapped[str | None] = db.mapped_column(db.Text)
    about_title: db.Mapped[str] = db.mapped_column(db.String(200), default="THE DEVELOPER BEHIND THE IDEAS.")
    about_intro: db.Mapped[str | None] = db.mapped_column(db.Text)
    about_body: db.Mapped[str | None] = db.mapped_column(db.Text)
    approach_text: db.Mapped[str | None] = db.mapped_column(db.Text)
    portrait_path: db.Mapped[str | None] = db.mapped_column(db.String(500))
    hero_badge_text: db.Mapped[str] = db.mapped_column(db.String(100), default="Freelance Developer")
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    def __repr__(self):
        return "<ProfileSettings>"


class SocialLink(db.Model):
    __tablename__ = "social_links"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    platform: db.Mapped[str] = db.mapped_column(db.String(50), unique=True, nullable=False)  # whatsapp, x, github, email, linkedin
    url: db.Mapped[str] = db.mapped_column(db.String(500), nullable=False)
    is_active: db.Mapped[bool] = db.mapped_column(db.Boolean, default=True)
    display_order: db.Mapped[int] = db.mapped_column(db.Integer, default=0)

    created_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    def __repr__(self):
        return f"<SocialLink {self.platform}>"


class WebsiteSettings(db.Model):
    """Single-row settings table."""
    __tablename__ = "website_settings"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)  # always 1
    site_title: db.Mapped[str] = db.mapped_column(db.String(200), default="AAMIR° — Freelance Developer")
    meta_description: db.Mapped[str | None] = db.mapped_column(db.Text)
    footer_text: db.Mapped[str] = db.mapped_column(db.Text, default="© All rights reserved.")
    contact_email: db.Mapped[str | None] = db.mapped_column(db.String(255))
    contact_phone: db.Mapped[str | None] = db.mapped_column(db.String(30))
    copyright_year: db.Mapped[int] = db.mapped_column(db.Integer, default=2026)
    og_image_path: db.Mapped[str | None] = db.mapped_column(db.String(500))
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    def __repr__(self):
        return "<WebsiteSettings>"
