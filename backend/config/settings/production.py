"""
Production settings.

Every value here comes from environment variables set on the host, never from a
committed .env file. Nothing in this module may fall back to a development
default: a missing variable should fail loudly at boot, not silently serve an
insecure app.
"""

from .base import *  # noqa: F401,F403

DEBUG = False

# base.py gives these development defaults so that tests and `manage.py check`
# run without a .env file. Re-reading them here with no default restores the
# fail-loudly contract for the only environment where it matters.
SECRET_KEY = env("SECRET_KEY")
TMDB_API_KEY = env("TMDB_API_KEY")

# Verification emails must link at the deployed frontend, never at localhost.
FRONTEND_URL = env("FRONTEND_URL").rstrip("/")

# Real mail delivery. Without this the console backend silently swallows every
# verification email and no account can ever be activated.
EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.smtp.EmailBackend",
)
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default=EMAIL_HOST_USER)

# Hosts this app may serve. Render injects RENDER_EXTERNAL_HOSTNAME at runtime,
# so the service works on its default *.onrender.com domain with no extra config.
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])

_render_host = env("RENDER_EXTERNAL_HOSTNAME", default=None)
if _render_host:
    ALLOWED_HOSTS.append(_render_host)

# Managed hosts hand out a single connection string rather than five separate
# variables. django-environ parses it into Django's DATABASES structure.
DATABASES = {"default": env.db("DATABASE_URL")}

# The deployed frontend's origin, e.g. https://cinemate.vercel.app
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=CORS_ALLOWED_ORIGINS)

# Django does not serve static files when DEBUG is False; WhiteNoise does.
STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

MIDDLEWARE.insert(
    MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1,
    "whitenoise.middleware.WhiteNoiseMiddleware",
)

# TLS is terminated at the platform's proxy, so Django only ever sees plain HTTP
# on the inside. Without this header it would redirect forever.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
