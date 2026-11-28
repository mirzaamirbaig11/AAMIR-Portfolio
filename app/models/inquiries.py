from datetime import datetime, timezone

import bcrypt

from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


def hash_ip(ip_str: str | None) -> str | None:
    if not ip_str:
        return None
    salt = b"aamir_portfolio_salt_2024"
    hashed = bcrypt.hashpw(ip_str.encode(), salt)
    return hashed.decode()


class Inquiry(db.Model):
    __tablename__ = "inquiries"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    full_name: db.Mapped[str] = db.mapped_column(db.String(200), nullable=False)
    email: db.Mapped[str] = db.mapped_column(db.String(255), nullable=False)
    phone: db.Mapped[str | None] = db.mapped_column(db.String(30))
    service: db.Mapped[str] = db.mapped_column(db.String(200), nullable=False)
    budget: db.Mapped[str | None] = db.mapped_column(db.String(100))
    description: db.Mapped[str] = db.mapped_column(db.Text, nullable=False)
    status: db.Mapped[str] = db.mapped_column(db.String(20), default="new", index=True)  # new|contacted|completed
    ip_hash: db.Mapped[str | None] = db.mapped_column(db.String(60))  # salted hash of IP
    created_at: db.Mapped[datetime] = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at: db.Mapped[datetime] = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)
