from datetime import datetime, timezone

from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class SkillCategory(db.Model):
    __tablename__ = "skill_categories"
    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    name: db.Mapped[str] = db.mapped_column(db.String(100), unique=True, nullable=False)
    slug: db.Mapped[str] = db.mapped_column(db.String(100), unique=True, nullable=False, index=True)
    display_order: db.Mapped[int] = db.mapped_column(db.Integer, default=0)
    skills = db.relationship("Skill", back_populates="category", lazy=True)

    created_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Skill(db.Model):
    __tablename__ = "skills"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    name: db.Mapped[str] = db.mapped_column(db.String(100), nullable=False)
    category_id: db.Mapped[int] = db.mapped_column(db.Integer, db.ForeignKey("skill_categories.id"), nullable=False)
    icon_key: db.Mapped[str | None] = db.mapped_column(db.String(100))  # devicon/lucide key
    icon_path: db.Mapped[str | None] = db.mapped_column(db.String(500))  # uploaded SVG/PNG
    proficiency: db.Mapped[int | None] = db.mapped_column(db.Integer)  # 0–100
    show_in_hero: db.Mapped[bool] = db.mapped_column(db.Boolean, default=False)
    is_published: db.Mapped[bool] = db.mapped_column(db.Boolean, default=False)
    display_order: db.Mapped[int] = db.mapped_column(db.Integer, default=0)

    category = db.relationship("SkillCategory", back_populates="skills", lazy=True)

    __table_args__ = (db.UniqueConstraint("name", "category_id", name="uq_skill_name_category"),)

    created_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)
