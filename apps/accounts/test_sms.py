"""T18: SMS backends — console in dev, Termii in production."""

import json
import logging
import urllib.error
from types import SimpleNamespace

import pytest
from django.conf import settings

from apps.accounts import channels
from apps.accounts.channels import SmsDeliveryError


class _FakeResponse:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False


def _user(phone="+2348031234567"):
    return SimpleNamespace(phone=phone, get_full_name=lambda: "", username="u")


def test_console_is_the_default_backend(settings):
    assert settings.SMS_BACKEND == "console"


def test_termii_credentials_default_to_empty(settings):
    # The settings must exist even in dev, or `SMS_BACKEND=termii` would
    # crash with AttributeError instead of a clear configuration error.
    assert settings.TERMII_API_KEY == ""
    assert settings.TERMII_SENDER_ID == ""


def test_console_backend_logs_the_code_in_debug(settings, caplog):
    settings.SMS_BACKEND = "console"
    settings.DEBUG = True
    with caplog.at_level(logging.INFO, logger="platform"):
        channels.send_code_sms(_user(), "482913")
    assert "482913" in caplog.text


def test_console_backend_hides_the_code_in_production(settings, caplog):
    settings.SMS_BACKEND = "console"
    settings.DEBUG = False
    with caplog.at_level(logging.INFO, logger="platform"):
        channels.send_code_sms(_user(), "482913")
    assert "482913" not in caplog.text
    assert "console backend" in caplog.text


def test_termii_payload_is_correct(settings, monkeypatch):
    settings.SMS_BACKEND = "termii"
    settings.TERMII_API_KEY = "test-api-key"
    settings.TERMII_SENDER_ID = "N-Alert"
    captured = {}

    def fake_urlopen(request, timeout=None):
        captured["url"] = request.full_url
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        return _FakeResponse(json.dumps({"code": "ok"}).encode("utf-8"))

    monkeypatch.setattr(channels.urllib.request, "urlopen", fake_urlopen)
    channels.send_code_sms(_user(), "482913")

    assert captured["url"] == "https://api.ng.termii.com/api/sms/send"
    assert captured["timeout"] == 10
    payload = captured["payload"]
    assert payload["to"] == "2348031234567"
    assert payload["from"] == "N-Alert"
    assert payload["api_key"] == "test-api-key"
    assert payload["type"] == "plain"
    assert payload["channel"] == "generic"
    assert "482913" in payload["sms"]


def test_termii_accepts_a_local_zero_phone(settings, monkeypatch):
    settings.SMS_BACKEND = "termii"
    settings.TERMII_API_KEY = "k"
    settings.TERMII_SENDER_ID = "N-Alert"
    captured = {}

    def fake_urlopen(request, timeout=None):
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return _FakeResponse(b'{"code": "ok"}')

    monkeypatch.setattr(channels.urllib.request, "urlopen", fake_urlopen)
    channels.send_code_sms(_user(phone="08031234567"), "482913")
    assert captured["payload"]["to"] == "2348031234567"


def test_termii_network_failure_raises_a_delivery_error(settings, monkeypatch):
    settings.SMS_BACKEND = "termii"
    settings.TERMII_API_KEY = "k"
    settings.TERMII_SENDER_ID = "N-Alert"

    def fake_urlopen(request, timeout=None):
        raise urllib.error.URLError("network down")

    monkeypatch.setattr(channels.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(SmsDeliveryError):
        channels.send_code_sms(_user(), "482913")


def test_termii_refusal_raises_a_delivery_error(settings, monkeypatch):
    settings.SMS_BACKEND = "termii"
    settings.TERMII_API_KEY = "k"
    settings.TERMII_SENDER_ID = "N-Alert"

    def fake_urlopen(request, timeout=None):
        return _FakeResponse(b'{"code": "error", "message": "Invalid sender"}')

    monkeypatch.setattr(channels.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(SmsDeliveryError):
        channels.send_code_sms(_user(), "482913")
