"""Slug generation utilities."""
import re
import unicodedata


def slugify(value: str) -> str:
    """Convert a string to a URL-safe slug."""
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = re.sub(r"[^\w\s-]", "", value).strip().lower()
    value = re.sub(r"[-\s]+", "-", value)
    return value


def unique_slug(value: str, model, field: str = "slug", session=None) -> str:
    """Generate a unique slug for a model."""
    from app.extensions import db

    base = slugify(value)
    slug = base
    counter = 1
    while True:
        q = db.select(model).where(getattr(model, field) == slug)
        existing = db.session.execute(q).scalar_one_or_none()
        if not existing:
            return slug
        counter += 1
        slug = f"{base}-{counter}"