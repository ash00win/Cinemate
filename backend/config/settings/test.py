"""
Test settings.

SQLite in memory rather than Postgres: nothing in this project uses a
Postgres-specific feature, and an in-process database means the suite runs
anywhere — a laptop with no server installed, or a CI runner with no service
container — in about a second.
"""

from .base import *  # noqa: F401,F403

DEBUG = False

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# Tests assert on mail.outbox, which only the locmem backend populates.
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

FRONTEND_URL = "https://cinemate.test"

TMDB_API_KEY = "test-api-key"

# Real hashing dominates the runtime of any suite that creates users.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Per-process cache, cleared between tests by the autouse fixture in conftest.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "cinemate-test",
    }
}

# Throttle counters live in the cache and would otherwise leak between tests,
# failing whichever test happened to run 61st. A rate of None means unlimited —
# an empty dict would raise ImproperlyConfigured instead.
REST_FRAMEWORK = {
    **REST_FRAMEWORK,  # noqa: F405
    "DEFAULT_THROTTLE_RATES": {"anon": None, "user": None},
}
