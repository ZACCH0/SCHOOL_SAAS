"""T18: Brevo HTTPS email backend (Render Free blocks SMTP)."""

import base64
import io
import json
import urllib.error

import pytest
from django.core.mail import EmailMessage, EmailMultiAlternatives

from apps.core import email_backends
from apps.core.email_backends import BrevoEmailBackend, EmailDeliveryError


class _FakeResponse:
    def __init__(self, body=b"{}"):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False


def _capture(monkeypatch, error=None):
    captured = {}

    def fake_urlopen(request, timeout=None):
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        if error is not None:
            raise error
        return _FakeResponse()

    monkeypatch.setattr(email_backends.urllib.request, "urlopen", fake_urlopen)
    return captured


@pytest.fixture
def brevo_settings(settings):
    settings.BREVO_API_KEY = "test-key"
    settings.DEFAULT_FROM_EMAIL = "Skulmark <no-reply@example.com>"
    settings.EMAIL_TIMEOUT = 15
    return settings


def test_console_is_the_default_provider(settings):
    assert settings.EMAIL_PROVIDER == "console"


def test_brevo_payload_carries_text_html_and_attachments(
    brevo_settings, monkeypatch
):
    captured = _capture(monkeypatch)
    message = EmailMultiAlternatives(
        subject="Reset your password",
        body="Plain text body",
        from_email="Skulmark <no-reply@example.com>",
        to=["Parent One <parent@example.com>"],
    )
    message.attach_alternative("<p>HTML body</p>", "text/html")
    message.attach("receipt.txt", b"hello", "text/plain")

    sent = BrevoEmailBackend().send_messages([message])

    assert sent == 1
    assert captured["url"] == "https://api.brevo.com/v3/smtp/email"
    assert captured["timeout"] == 15
    assert captured["headers"]["Api-key"] == "test-key"
    payload = captured["payload"]
    assert payload["sender"] == {
        "email": "no-reply@example.com",
        "name": "Skulmark",
    }
    assert payload["to"] == [{"email": "parent@example.com", "name": "Parent One"}]
    assert payload["subject"] == "Reset your password"
    assert payload["textContent"] == "Plain text body"
    assert payload["htmlContent"] == "<p>HTML body</p>"
    assert payload["attachment"] == [
        {
            "name": "receipt.txt",
            "content": base64.b64encode(b"hello").decode("ascii"),
        }
    ]


def test_brevo_uses_the_default_sender_when_the_message_has_none(
    brevo_settings, monkeypatch
):
    captured = _capture(monkeypatch)
    message = EmailMessage("Subject", "Body", None, ["a@example.com"])
    BrevoEmailBackend().send_messages([message])
    assert captured["payload"]["sender"]["email"] == "no-reply@example.com"


def test_brevo_http_error_raises_a_delivery_error(brevo_settings, monkeypatch):
    error = urllib.error.HTTPError(
        "https://api.brevo.com/v3/smtp/email",
        400,
        "Bad Request",
        {},
        io.BytesIO(b'{"message": "sender not verified"}'),
    )
    _capture(monkeypatch, error=error)
    message = EmailMessage("Subject", "Body", None, ["a@example.com"])
    with pytest.raises(EmailDeliveryError):
        BrevoEmailBackend().send_messages([message])


def test_brevo_network_error_raises_a_delivery_error(brevo_settings, monkeypatch):
    _capture(monkeypatch, error=urllib.error.URLError("network down"))
    message = EmailMessage("Subject", "Body", None, ["a@example.com"])
    with pytest.raises(EmailDeliveryError):
        BrevoEmailBackend().send_messages([message])


def test_fail_silently_returns_zero_instead_of_raising(
    brevo_settings, monkeypatch
):
    _capture(monkeypatch, error=urllib.error.URLError("network down"))
    message = EmailMessage("Subject", "Body", None, ["a@example.com"])
    assert BrevoEmailBackend(fail_silently=True).send_messages([message]) == 0


def test_a_message_without_recipients_is_refused(brevo_settings, monkeypatch):
    _capture(monkeypatch)
    message = EmailMessage("Subject", "Body", None, [])
    with pytest.raises(EmailDeliveryError):
        BrevoEmailBackend().send_messages([message])


def test_multiple_messages_are_counted(brevo_settings, monkeypatch):
    _capture(monkeypatch)
    messages = [
        EmailMessage("One", "Body", None, ["a@example.com"]),
        EmailMessage("Two", "Body", None, ["b@example.com"]),
    ]
    assert BrevoEmailBackend().send_messages(messages) == 2
