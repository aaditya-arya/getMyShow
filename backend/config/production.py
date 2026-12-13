"""Environment-only production settings; never loads the developer's .env file."""

from urllib.parse import urlsplit

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F403

DEBUG = False
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or SECRET_KEY.startswith("django-insecure-"):
    raise ImproperlyConfigured("Production requires a strong, independently generated DJANGO_SECRET_KEY.")

ALLOWED_HOSTS = [host.strip() for host in os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",") if host.strip()]
if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("Set explicit DJANGO_ALLOWED_HOSTS for production.")

database_url = os.getenv("DATABASE_URL", "")
if not database_url:
    raise ImproperlyConfigured("Production requires a hosted PostgreSQL DATABASE_URL.")
try:
    database = dj_database_url.parse(database_url, conn_max_age=60, conn_health_checks=True)
except (ValueError, KeyError) as error:
    raise ImproperlyConfigured("Invalid production DATABASE_URL.") from None
if database["ENGINE"] != "django.db.backends.postgresql" or not database.get("HOST"):
    raise ImproperlyConfigured("Production DATABASE_URL must use hosted PostgreSQL.")
sslmode = database.setdefault("OPTIONS", {}).setdefault("sslmode", "require")
if sslmode not in ("require", "verify-ca", "verify-full"):
    raise ImproperlyConfigured("Production PostgreSQL connections must require TLS.")
database["TEST"] = {"NAME": "test_event_booking"}
DATABASES = {"default": database}

for origin in CORS_ALLOWED_ORIGINS:
    parsed = urlsplit(origin)
    if parsed.scheme != "https" or not parsed.netloc or parsed.path or parsed.query or parsed.fragment:
        raise ImproperlyConfigured("Production CORS origins must be explicit HTTPS origins without paths.")
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
# Enable only where the trusted hosting proxy strips client-supplied headers.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if os.getenv("DJANGO_TRUST_PROXY_HTTPS", "false").lower() == "true" else None
STATIC_ROOT = BASE_DIR / "staticfiles"
