from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class AdminUser(db.Model):
    __tablename__ = "admin_users"

    id: db.Mapped[int] = db.mapped_column(db.Integer, primary_key=True)
    email: db.Mapped[str] = db.mapped_column(db.String(255), unique=True, index=True, nullable=False)
    password_hash: db.Mapped[str] = db.mapped_column(db.String(255), nullable=False)
    is_active: db.Mapped[bool] = db.mapped_column(db.Boolean, default=True, nullable=False)
    last_login_at: db.Mapped[datetime | None] = db.mapped_column(db.DateTime(timezone=True))
    failed_attempts: db.Mapped[int] = db.mapped_column(db.Integer, default=0, nullable=False)
    locked_until: db.Mapped[datetime | None] = db.mapped_column(db.DateTime(timezone=True))
    created_at: db.Mapped[datetime] = db.mapped_column(db.DateTime(timezone=True), default=utcnow)
    updated_at: db.Mapped[datetime] = db.mapped_column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    def __repr__(self) -> str:
        return f"<AdminUser {self.email}>"

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_locked(self) -> bool:
        if not self.locked_until:
            return False
        return self.locked_until.replace(tzinfo=timezone.utc) > datetime.now(timezone.utc)

    def register_failed_attempt(self) -> None:
        self.failed_attempts += 1
        if self.failed_attempts >= 5:
            self.locked_until = datetime.now(timezone.utc).replace(
                microsecond=0
            ) + __import__("datetime").timedelta(minutes=15)

    def reset_failed_attempts(self) -> None:
        self.failed_attempts = 0
        self.locked_until = None

    # Flask-Login required methods/properties
    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    def get_id(self) -> str:
        return str(self.id)
