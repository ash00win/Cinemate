"""
Local development settings.

Safe to be permissive here — this module is never loaded in production
(wsgi.py defaults to config.settings.production).
"""

from .base import *  # noqa: F401,F403

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "0.0.0.0"]
