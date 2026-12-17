from .base import *  # noqa: F401,F403

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", ".localhost"]  # .localhost lets <slug>.localhost:8000 work
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"