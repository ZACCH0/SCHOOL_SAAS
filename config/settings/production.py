"""T18: production settings for Render Free + Neon + Backblaze B2.

Everything secret or environment-specific comes from env vars; nothing is
hard-coded. Local smoke tests can still run this file without Neon or B2
because each block only activates when its variables are present.

Render Free blocks outbound SMTP (ports 25/465/587), so real email goes
through Brevo's HTTPS API. `EMAIL_PROVIDER=console` keeps dev/test free.
"""

import dj_database_url
from botocore.config import Config as BotoConfig
from decouple import Csv, config
from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403

DEBUG = False
ALLOWED_HOSTS = config("ALLOWED_HOSTS", cast=Csv())
CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", default="", cast=Csv())

# --- Database: Neon pooled connection -------------------------------------
# Render has no database of its own here; Neon holds the data. Use the
# POOLED URL (host contains "-pooler") so many short requests share a few
# real connections.
DATABASE_URL = config("DATABASE_URL", default="")
DATABASES = dict(DATABASES)  # never mutate the shared base settings dict
if DATABASE_URL:
    DATABASES["default"] = dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=0,
        conn_health_checks=False,
    )

# PgBouncer (Neon pooler) runs in transaction mode and does not support
# server-side cursors. Holding connections would keep Neon compute awake.
DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
DATABASES["default"]["CONN_MAX_AGE"] = 0

# --- HTTPS ----------------------------------------------------------------
SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", default=True, cast=bool)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
# Start small, then raise to 31536000 (one year) once HTTPS is confirmed working.
SECURE_HSTS_SECONDS = config("SECURE_HSTS_SECONDS", default=3600, cast=int)
X_FRAME_OPTIONS = "DENY"

# --- Email ----------------------------------------------------------------
# Render Free cannot open SMTP connections, so the real provider is Brevo's
# HTTPS API. `smtp` is kept for paid hosts or local production smoke tests.
EMAIL_PROVIDER = config("EMAIL_PROVIDER", default="console")
DEFAULT_FROM_EMAIL = config(
    "DEFAULT_FROM_EMAIL", default="Skulmark <no-reply@skulmark.com>"
)
SERVER_EMAIL = DEFAULT_FROM_EMAIL
EMAIL_TIMEOUT = config("EMAIL_TIMEOUT", default=15, cast=int)

if EMAIL_PROVIDER == "brevo":
    BREVO_API_KEY = config("BREVO_API_KEY", default="")
    if not BREVO_API_KEY:
        raise ImproperlyConfigured(
            "EMAIL_PROVIDER=brevo requires the BREVO_API_KEY environment variable."
        )
    EMAIL_BACKEND = "apps.core.email_backends.BrevoEmailBackend"
elif EMAIL_PROVIDER == "smtp":
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = config("EMAIL_HOST", default="")
    EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
    EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)
    EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
    EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
else:
    # Safe default: never fail silently, never send a real message by accident.
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Where Django sends 500 error alerts (DEBUG=False).
ADMINS = [(email, email) for email in config("ADMIN_EMAILS", default="", cast=Csv())]

# --- SMS ------------------------------------------------------------------
# `console` costs nothing; `termii` sends real messages. Fail fast rather than
# discovering the missing credentials when a user asks for a reset code.
SMS_BACKEND = config("SMS_BACKEND", default="console")
if SMS_BACKEND == "termii":
    TERMII_API_KEY = config("TERMII_API_KEY", default="")
    TERMII_SENDER_ID = config("TERMII_SENDER_ID", default="")
    if not TERMII_API_KEY or not TERMII_SENDER_ID:
        raise ImproperlyConfigured(
            "SMS_BACKEND=termii requires TERMII_API_KEY and TERMII_SENDER_ID."
        )

# --- Media files: Backblaze B2 (S3-compatible) ---------------------------
AWS_STORAGE_BUCKET_NAME = config("AWS_STORAGE_BUCKET_NAME", default="")
AWS_S3_ENDPOINT_URL = config("AWS_S3_ENDPOINT_URL", default="")
AWS_ACCESS_KEY_ID = config("AWS_ACCESS_KEY_ID", default="")
AWS_SECRET_ACCESS_KEY = config("AWS_SECRET_ACCESS_KEY", default="")
AWS_S3_REGION_NAME = config("AWS_S3_REGION_NAME", default="auto")

if AWS_STORAGE_BUCKET_NAME:
    STORAGES = dict(STORAGES)
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": AWS_STORAGE_BUCKET_NAME,
            "endpoint_url": AWS_S3_ENDPOINT_URL,
            "access_key": AWS_ACCESS_KEY_ID,
            "secret_key": AWS_SECRET_ACCESS_KEY,
            "region_name": AWS_S3_REGION_NAME,
            "signature_version": "s3v4",
            "addressing_style": "virtual",
            # Private bucket: every download gets a short signed URL.
            "querystring_auth": True,
            "querystring_expire": 3600,
            "file_overwrite": False,
            "default_acl": None,
            # boto3 >= 1.36 sends checksum headers by default. Backblaze B2
            # rejects some of them, so only send checksums when required.
            "client_config": BotoConfig(
                request_checksum_calculation="when_required",
                response_checksum_validation="when_required",
            ),
        },
    }

# --- Login lockout behind Render's proxy ----------------------------------
# Render forwards the real client IP in X-Forwarded-For; axes must read one
# proxy hop so a wrong password counts against the right address.
AXES_IPWARE_PROXY_COUNT = 1
