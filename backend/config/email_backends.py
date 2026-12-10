"""И-мэйл илгээх backend-ууд.

Render-ийн ҮНЭГҮЙ (free) web service нь гадагш чиглэсэн SMTP портуудыг
(25, 465, 587) хаадаг тул smtp.gmail.com:587 рүү холбогдох оролдлого
timeout болж унана. Зөвхөн 443 (HTTPS) нээлттэй.

Иймд энд и-мэйлийг SMTP-ээр биш, нийлүүлэгчийн HTTPS API-гаар (443 порт)
илгээдэг backend-ийг бичив. Resend эсвэл Brevo-гийн API түлхүүр
тохируулсан үед Django автоматаар үүнийг сонгоно (settings.py-г харна уу).

Шаардлагатай орчны хувьсагч:
  RESEND_API_KEY=re_xxx          # https://resend.com (сард 3000 и-мэйл үнэгүй)
      эсвэл
  BREVO_API_KEY=xkeysib-xxx      # https://brevo.com (өдөрт 300 и-мэйл үнэгүй)
  DEFAULT_FROM_EMAIL=Аялгуу <no-reply@таны-домэйн>
"""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from email.header import decode_header
from email.utils import parseaddr

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)

TIMEOUT = 20


class EmailApiError(Exception):
    """И-мэйлийн API буцаасан алдаа — хариуны биеийг хамт авч явна.

    Brevo-гийн хамгийн түгээмэл алдаа бол 400 "sender email is invalid"
    буюу илгээгч хаяг баталгаажаагүй байх. Тэр тайлбар нь хариуны биед
    байдаг тул алдааны мэдэгдэлд оруулж өгөх нь оношлоход чухал.
    """


def _split_address(address: str) -> tuple[str, str]:
    """"Нэр <хаяг>" хэлбэрийг (нэр, хаяг) болгон салгана.

    Django-гийн formataddr нь кирилл нэрийг RFC2047-оор кодолдог
    (=?utf-8?b?...?=). SMTP-д тэр нь зөв боловч JSON API руу илгээвэл
    хүлээн авагчид кодолсон хэлбэрээрээ харагдана. Тиймээс буцааж
    энгийн UTF-8 текст болгоно.
    """
    name, email = parseaddr(address or "")
    if name:
        try:
            name = "".join(
                part.decode(charset or "utf-8", "replace") if isinstance(part, bytes) else part
                for part, charset in decode_header(name)
            )
        except Exception:
            pass
    return name.strip(), (email or address or "").strip()


def _format_address(address: str) -> str:
    """JSON API-д тохирох "Нэр <хаяг>" мөр (кирилл нэр кодлогдохгүй)."""
    name, email = _split_address(address)
    if not name:
        return email
    safe = name.replace("\\", "").replace('"', "")
    return f'"{safe}" <{email}>'


def _post_json(url: str, payload: dict, headers: dict) -> None:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    request.add_header("Content-Type", "application/json")
    for key, value in headers.items():
        request.add_header(key, value)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        response.read()


class HttpApiEmailBackend(BaseEmailBackend):
    """Resend / Brevo-гийн HTTPS API-гаар и-мэйл илгээнэ (443 порт)."""

    def send_messages(self, email_messages):
        if not email_messages:
            return 0

        resend_key = (getattr(settings, "RESEND_API_KEY", "") or "").strip()
        brevo_key = (getattr(settings, "BREVO_API_KEY", "") or "").strip()
        if not resend_key and not brevo_key:
            message = "RESEND_API_KEY эсвэл BREVO_API_KEY тохируулаагүй байна."
            if not self.fail_silently:
                raise ValueError(message)
            logger.error(message)
            return 0

        sent = 0
        for message in email_messages:
            try:
                if resend_key:
                    self._send_resend(message, resend_key)
                else:
                    self._send_brevo(message, brevo_key)
                sent += 1
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", "replace").strip()
                logger.error("И-мэйл API алдаа (%s): %s", exc.code, body)
                if not self.fail_silently:
                    raise EmailApiError(f"HTTP {exc.code} — {body[:400]}") from exc
            except Exception:
                logger.exception("И-мэйл илгээхэд алдаа гарлаа")
                if not self.fail_silently:
                    raise
        return sent

    def _send_resend(self, message, api_key: str) -> None:
        _post_json(
            "https://api.resend.com/emails",
            {
                "from": _format_address(message.from_email or settings.DEFAULT_FROM_EMAIL),
                "to": list(message.to),
                "subject": message.subject,
                "text": message.body,
            },
            {"Authorization": f"Bearer {api_key}"},
        )

    def _send_brevo(self, message, api_key: str) -> None:
        name, email = _split_address(message.from_email or settings.DEFAULT_FROM_EMAIL)
        sender = {"email": email}
        if name:
            sender["name"] = name
        _post_json(
            "https://api.brevo.com/v3/smtp/email",
            {
                "sender": sender,
                "to": [{"email": address} for address in message.to],
                "subject": message.subject,
                "textContent": message.body,
            },
            {"api-key": api_key},
        )
