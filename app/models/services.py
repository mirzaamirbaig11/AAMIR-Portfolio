from datetime import datetime, timezone

from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Service(db.Model):
    __tablename__ = "services"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    title: db.Mapped[str] = db.mapped_column(db.String(200), nullable=False)
    slug: db.Mapped[str] = db.mapped_column(db.String(200), unique=True, index=True, nullable=False)
    description: db.Mapped[str | None] = db.mapped_column(db.Text)
    icon_key: db.Mapped[str | None] = db.mapped_column(db.String(100))
    features: db.Mapped[str | None] = db.mapped_column(db.Text)  # one per line
    image_path: db.Mapped[str | None] = db.mapped_column(db.String(500))
    is_published: db.Mapped[bool] = db.mapped_column(db.Boolean, default=False)
    display_order: db.Mapped[int] = db.mapped_column(db.Integer, default=0)

    created_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    @property
    def feature_list(self):
        if not self.features:
            return []
        return [line.strip() for line in self.features.splitlines() if line.strip()]
