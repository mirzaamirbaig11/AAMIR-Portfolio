import os
from dotenv import load_dotenv

load_dotenv()


def get_bool(val: str, default: bool = False) -> bool:
    return val.lower() in ("1", "true", "yes", "on") if val else default


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB upload limit

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"

    # Upload paths
    UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "static", "uploads")
    PORTRAIT_DIR = os.path.join(os.path.dirname(__file__), "app", "static", "images")

    @classmethod
    def init_app(cls, app):
        for d in [cls.UPLOAD_DIR, cls.UPLOAD_DIR + "/projects", cls.UPLOAD_DIR + "/portraits",
                  cls.UPLOAD_DIR + "/icons", cls.UPLOAD_DIR + "/og", cls.UPLOAD_DIR + "/screenshots"]:
            os.makedirs(d, exist_ok=True)


class DevConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///aamir_dev.db")


class TestConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
    WTF_CSRF_ENABLED = False  # tests manage CSRF manually
    SERVER_NAME = "localhost"


class ProdConfig(BaseConfig):
    DEBUG = False
    # Production must read the database from .env (DATABASE_URL); falls back to the local SQLite file
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///aamir_dev.db")
    SECURE_COOKIES = True
    SESSION_COOKIE_SECURE = get_bool(os.getenv("SESSION_COOKIE_SECURE", "0"))
    REMEMBER_COOKIE_SECURE = get_bool(os.getenv("REMEMBER_COOKIE_SECURE", "0"))


config_map = {"development": DevConfig, "testing": TestConfig, "production": ProdConfig}
default_key = "development"
