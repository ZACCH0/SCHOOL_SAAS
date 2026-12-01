"""HTTPS email backend for hosts that block outbound SMTP (Render Free).

Brevo is used because it lets you verify a single sender address, so the
pilot needs no purchased domain. The code uses the standard library only.

Enable it with ``EMAIL_PROVIDER=brevo`` and ``BREVO_API_KEY=...``. The
default remains the console backend, so development never sends real mail.
"""

import base64
import json
import logging
import urllib.error
import urllib.request
from email.utils import parseaddr

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger("platform")

BREVO_URL = "https://api.brevo.com/v3/smtp/email"


class EmailDeliveryError(Exception):
    """The email provider refused the message or could not be reached."""


def _address(value):
    """Turn 'Name <a@b.com>' into Brevo's {"email", "name"} shape."""
    name, email = parseaddr(value or "")
    address = {"email": email or value or ""}
    if name:
        address["name"] = name
    return address


def _text_body(message):
    body = message.body
    if isinstance(body, bytes):
        return body.decode("utf-8", "replace")
    return body or ""


def _html_body(message):
    # Only EmailMultiAlternatives carries `alternatives`.
    for content, mimetype in getattr(message, "alternatives", []):
        if mimetype == "text/html":
            return content.decode("utf-8", "replace") if isinstance(content, bytes) else content
    return ""


def _attachments(message):
    rows = []
    for attachment in message.attachments:
        if isinstance(attachment, tuple):
            filename, content, _mimetype = attachment
        else:  # MIMEBase
            filename = attachment.get_filename()
            content = attachment.get_payload(decode=True)
        if isinstance(content, str):
            content = content.encode("utf-8")
        rows.append(
            {
                "name": filename or "attachment",
                "content": base64.b64encode(content).decode("ascii"),
            }
        )
    return rows


class BrevoEmailBackend(BaseEmailBackend):
    """Send Django email through Brevo's HTTPS API (port 443)."""

    def send_messages(self, email_messages):
        if not email_messages:
            return 0

        sent = 0
        for message in email_messages:
            try:
                self._send(message)
            except EmailDeliveryError as exc:
                if not self.fail_silently:
                    raise
                logger.error("Brevo email to %s failed: %s", message.to, exc)
            else:
                sent += 1
        return sent

    def _send(self, message):
        payload = self._payload(message)
        request = urllib.request.Request(
            BREVO_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "api-key": settings.BREVO_API_KEY,
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request, timeout=settings.EMAIL_TIMEOUT
            ) as response:
                response.read()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:500]
            logger.error("Brevo refused email (HTTP %s): %s", exc.code, body)
            raise EmailDeliveryError("The email could not be sent.") from exc
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            logger.error("Brevo email failed: %s", exc)
            raise EmailDeliveryError("The email could not be sent.") from exc

    def _payload(self, message):
        recipients = [address for address in message.to if address]
        if not recipients:
            raise EmailDeliveryError("The email has no recipients.")

        payload = {
            "sender": _address(message.from_email or settings.DEFAULT_FROM_EMAIL),
            "to": [_address(address) for address in recipients],
            "subject": message.subject or "",
        }

        cc = [address for address in (message.cc or []) if address]
        if cc:
            payload["cc"] = [_address(address) for address in cc]
        bcc = [address for address in (message.bcc or []) if address]
        if bcc:
            payload["bcc"] = [_address(address) for address in bcc]

        reply_to = [address for address in (message.reply_to or []) if address]
        if reply_to:
            payload["replyTo"] = _address(reply_to[0])

        text = _text_body(message)
        if text:
            payload["textContent"] = text
        html = _html_body(message)
        if html:
            payload["htmlContent"] = html

        if message.extra_headers:
            payload["headers"] = {
                str(key): str(value) for key, value in message.extra_headers.items()
            }

        attachments = _attachments(message)
        if attachments:
            payload["attachment"] = attachments

        return payload
