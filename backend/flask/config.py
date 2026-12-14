import os
from dotenv import load_dotenv

load_dotenv()


def sqlalchemy_database_uri():
    """Use psycopg 3, which is the PostgreSQL driver installed by this app."""
    uri = os.environ["DATABASE_URL"]
    if uri.startswith("postgresql://"):
        return uri.replace("postgresql://", "postgresql+psycopg://", 1)
    return uri


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    JWT_SIGNING_KEY = os.environ.get("JWT_SIGNING_KEY")
    DJANGO_API_URL = os.environ.get("DJANGO_API_URL", "http://django:8000").rstrip("/")
    SQLALCHEMY_DATABASE_URI = sqlalchemy_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Sesión (cookie firmada que guarda el access token de Auth0)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE")

    BEHIND_PROXY = os.environ.get("BEHIND_PROXY")

    # Auth0
    AUTH0_DOMAIN = os.environ.get("AUTH0_DOMAIN")
    AUTH0_AUDIENCE = os.environ.get("AUTH0_AUDIENCE")
    AUTH0_CLIENT_ID = os.environ.get("AUTH0_CLIENT_ID")
    AUTH0_CLIENT_SECRET = os.environ.get("AUTH0_CLIENT_SECRET")


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = os.environ.get("TEST_DATABASE_URL", "")
    AUTH0_DOMAIN = "test-tenant.us.auth0.com"
    AUTH0_AUDIENCE = "todoapp-api"
    AUTH0_CLIENT_ID = "test-client-id"
    AUTH0_CLIENT_SECRET = "test-client-secret"
