"""T18: deployment settings — static files, Neon database, B2 storage, email."""

import importlib

import pytest
from django.conf import settings as django_settings
from django.core.exceptions import ImproperlyConfigured


def test_static_root_and_whitenoise_are_configured():
    assert django_settings.STATIC_ROOT.name == "staticfiles"
    assert "whitenoise.middleware.WhiteNoiseMiddleware" in django_settings.MIDDLEWARE
    assert (
        django_settings.STORAGES["staticfiles"]["BACKEND"]
        == "whitenoise.storage.CompressedStaticFilesStorage"
    )


def test_media_defaults_to_the_local_disk_in_dev():
    assert (
        django_settings.STORAGES["default"]["BACKEND"]
        == "django.core.files.storage.FileSystemStorage"
    )


def test_console_email_is_the_default_in_dev():
    assert django_settings.EMAIL_PROVIDER == "console"


def test_production_reads_the_neon_pooled_database(monkeypatch):
    monkeypatch.setenv("ALLOWED_HOSTS", "skulmark.onrender.com")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://skul:secret@ep-cool-name-123456-pooler.eu-central-1.aws.neon.tech/neondb?sslmode=require",
    )
    monkeypatch.setenv("AWS_STORAGE_BUCKET_NAME", "skulmark-medias")
    monkeypatch.setenv(
        "AWS_S3_ENDPOINT_URL", "https://s3.us-east-005.backblazeb2.com"
    )
    monkeypatch.setenv("AWS_S3_REGION_NAME", "us-east-005")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "key")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "secret")

    import config.settings.production as production

    try:
        importlib.reload(production)

        db = production.DATABASES["default"]
        assert "pooler" in db["HOST"]
        assert db["NAME"] == "neondb"
        assert db["DISABLE_SERVER_SIDE_CURSORS"] is True
        assert db["CONN_MAX_AGE"] == 0

        storage = production.STORAGES["default"]
        assert storage["BACKEND"] == "storages.backends.s3.S3Storage"
        assert storage["OPTIONS"]["bucket_name"] == "skulmark-medias"
        assert storage["OPTIONS"]["region_name"] == "us-east-005"
        assert storage["OPTIONS"]["querystring_auth"] is True
        assert storage["OPTIONS"]["default_acl"] is None
        assert storage["OPTIONS"]["client_config"] is not None

        assert production.AXES_IPWARE_PROXY_COUNT == 1
        assert production.SECURE_SSL_REDIRECT is True
        assert production.EMAIL_BACKEND.endswith("console.EmailBackend")
    finally:
        # Reload with the test env still in place: the module keeps working
        # values, and the live django.conf.settings object is untouched.
        importlib.reload(production)


def test_production_switches_to_termii_when_selected(monkeypatch):
    monkeypatch.setenv("ALLOWED_HOSTS", "skulmark.onrender.com")
    monkeypatch.setenv("SMS_BACKEND", "termii")
    monkeypatch.setenv("TERMII_API_KEY", "test-key")
    monkeypatch.setenv("TERMII_SENDER_ID", "N-Alert")

    import config.settings.production as production

    try:
        importlib.reload(production)
        assert production.SMS_BACKEND == "termii"
        assert production.TERMII_API_KEY == "test-key"
        assert production.TERMII_SENDER_ID == "N-Alert"
    finally:
        monkeypatch.delenv("SMS_BACKEND")
        monkeypatch.delenv("TERMII_API_KEY")
        monkeypatch.delenv("TERMII_SENDER_ID")
        importlib.reload(production)


def test_production_refuses_termii_without_credentials(monkeypatch):
    monkeypatch.setenv("ALLOWED_HOSTS", "skulmark.onrender.com")
    monkeypatch.setenv("SMS_BACKEND", "termii")

    import config.settings.production as production

    try:
        with pytest.raises(ImproperlyConfigured):
            importlib.reload(production)
    finally:
        monkeypatch.delenv("SMS_BACKEND")
        importlib.reload(production)


def test_production_switches_to_brevo_when_selected(monkeypatch):
    monkeypatch.setenv("ALLOWED_HOSTS", "skulmark.onrender.com")
    monkeypatch.setenv("EMAIL_PROVIDER", "brevo")
    monkeypatch.setenv("BREVO_API_KEY", "test-key")

    import config.settings.production as production

    try:
        importlib.reload(production)
        assert production.EMAIL_BACKEND == "apps.core.email_backends.BrevoEmailBackend"
        assert production.BREVO_API_KEY == "test-key"
    finally:
        importlib.reload(production)
