"""Pluggable channels for one-time codes.

Email is free and always on. SMS has two backends, chosen by `SMS_BACKEND`:

- ``console`` (default): logs the code, costs nothing, used in dev/test;
- ``termii``: real Nigerian SMS provider, used in production.

Termii is called with the standard library only (no new HTTP package).
A provider failure raises ``SmsDeliveryError`` so views can show a friendly
message instead of a 500, and the code is never logged at INFO in production.
"""

import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from django.core import mail

logger = logging.getLogger("platform")

_CODE_EMAIL_SUBJECT = "Your Skulmark code"
_TERMII_URL = "https://api.ng.termii.com/api/sms/send"


class SmsDeliveryError(Exception):
    """The SMS provider could not be reached or refused the message."""


def _sms_text(code):
    return (
        f"Your Skulmark verification code is {code}. "
        "It works once and expires in 10 minutes."
    )


def _termii_phone(phone):
    """Termii wants digits only, with the country code and no plus sign."""
    digits = "".join(ch for ch in (phone or "") if ch.isdigit())
    if digits.startswith("0"):
        digits = "234" + digits[1:]
    return digits


def _send_termii(phone, text):
    """POST one SMS to Termii. Raises SmsDeliveryError on any failure."""
    payload = {
        "to": _termii_phone(phone),
        "from": settings.TERMII_SENDER_ID,
        "sms": text,
        "type": "plain",
        "channel": "generic",
        "api_key": settings.TERMII_API_KEY,
    }
    request = urllib.request.Request(
        _TERMII_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            body = json.loads(response.read().decode("utf-8") or "{}")
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        logger.error("Termii SMS to %s failed: %s", phone, exc)
        raise SmsDeliveryError("The SMS could not be sent.") from exc

    if body.get("code") != "ok":
        logger.error(
            "Termii refused SMS to %s: %s", phone, body.get("message", body)
        )
        raise SmsDeliveryError("The SMS could not be sent.")


def send_code_email(user, code):
    """Email a 6-digit code (free)."""
    mail.send_mail(
        subject=_CODE_EMAIL_SUBJECT,
        message=(
            f"Hello {user.get_full_name() or user.username},\n\n"
            f"Your verification code is {code}.\n"
            "It works once and expires in 10 minutes.\n\n"
            "If you did not ask for this, ignore this message."
        ),
        from_email=None,
        recipient_list=[user.email],
        fail_silently=False,
    )


def send_code_sms(user, code):
    """Send a 6-digit code by SMS through the configured backend."""
    text = _sms_text(code)
    if getattr(settings, "SMS_BACKEND", "console") == "termii":
        _send_termii(user.phone, text)
        return

    if settings.DEBUG:
        # Development only: seeing the code in the console is the point.
        logger.info("SMS to %s: %s", user.phone, text)
    else:
        logger.info("SMS to %s sent through the console backend.", user.phone)
