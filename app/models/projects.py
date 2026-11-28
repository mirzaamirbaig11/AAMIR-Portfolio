from datetime import datetime, timezone

from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class ProjectCategory(db.Model):
    __tablename__ = "project_categories"
    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    name: db.Mapped[str] = db.mapped_column(db.String(100), unique=True, nullable=False)
    slug: db.Mapped[str] = db.mapped_column(db.String(100), unique=True, nullable=False, index=True)
    display_order: db.Mapped[int] = db.mapped_column(db.Integer, default=0)
    projects = db.relationship("Project", back_populates="category", lazy=True)

    created_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)


# Association table for many-to-many between projects and technologies
project_technologies = db.Table(
    "project_technologies",
    db.Column("project_id", db.Integer, db.ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    db.Column("technology_id", db.Integer, db.ForeignKey("technologies.id", ondelete="CASCADE"), primary_key=True),
)


class Technology(db.Model):
    __tablename__ = "technologies"
    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    name: db.Mapped[str] = db.mapped_column(db.String(50), unique=True, nullable=False)

    created_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ProjectImage(db.Model):
    __tablename__ = "project_images"
    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    project_id: db.Mapped[int] = db.mapped_column(db.Integer, db.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    image_path: db.Mapped[str] = db.mapped_column(db.String(500), nullable=False)
    caption: db.Mapped[str | None] = db.mapped_column(db.String(200))
    display_order: db.Mapped[int] = db.mapped_column(db.Integer, default=0)

    def __repr__(self) -> str:
        return f"<ProjectImage {self.id}>"


class Project(db.Model):
    __tablename__ = "projects"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    name: db.Mapped[str] = db.mapped_column(db.String(200), nullable=False)
    slug: db.Mapped[str] = db.mapped_column(db.String(200), unique=True, index=True, nullable=False)
    short_description: db.Mapped[str | None] = db.mapped_column(db.Text)
    long_description: db.Mapped[str | None] = db.mapped_column(db.Text)
    category_id: db.Mapped[int | None] = db.mapped_column(db.Integer, db.ForeignKey("project_categories.id"))
    features: db.Mapped[str | None] = db.mapped_column(db.Text)  # one per line
    live_url: db.Mapped[str | None] = db.mapped_column(db.String(500))
    demo_url: db.Mapped[str | None] = db.mapped_column(db.String(500))
    github_url: db.Mapped[str | None] = db.mapped_column(db.String(500))
    thumbnail_path: db.Mapped[str | None] = db.mapped_column(db.String(500))
    card_color: db.Mapped[str | None] = db.mapped_column(db.String(7), default="#4A90E2")  # hex
    is_concept: db.Mapped[bool] = db.mapped_column(db.Boolean, default=False)
    is_featured: db.Mapped[bool] = db.mapped_column(db.Boolean, default=False)
    is_published: db.Mapped[bool] = db.mapped_column(db.Boolean, default=False)
    display_order: db.Mapped[int] = db.mapped_column(db.Integer, default=0)

    category = db.relationship("ProjectCategory", back_populates="projects", lazy=True)
    images = db.relationship("ProjectImage", backref="project", lazy=True, cascade="all, delete-orphan", order_by="ProjectImage.display_order")
    technologies = db.relationship("Technology", secondary=project_technologies, lazy="subquery", backref=db.backref("projects", lazy=True))

    created_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    @property
    def feature_list(self):
        if not self.features:
            return []
        return [line.strip() for line in self.features.splitlines() if line.strip()]
