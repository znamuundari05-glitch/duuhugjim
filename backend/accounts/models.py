import secrets
from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

CODE_TTL = timedelta(minutes=10)
RESEND_COOLDOWN = timedelta(seconds=60)
MAX_ATTEMPTS = 5


class EmailVerification(models.Model):
    """Бүртгүүлсэн хэрэглэгчийн и-мэйлд илгээсэн 6 оронтой код (hash хэлбэрээр хадгална)."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="email_verification")
    code_hash = models.CharField(max_length=128)
    sent_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)

    @classmethod
    def issue(cls, user):
        """Шинэ код үүсгэж хадгална, кодыг өөрийг нь буцаана (и-мэйлээр илгээхэд)."""
        code = f"{secrets.randbelow(10**6):06d}"
        now = timezone.now()
        cls.objects.update_or_create(
            user=user,
            defaults={"code_hash": make_password(code), "sent_at": now, "expires_at": now + CODE_TTL, "attempts": 0},
        )
        return code

    @property
    def expired(self):
        return timezone.now() > self.expires_at

    @property
    def can_resend(self):
        return timezone.now() >= self.sent_at + RESEND_COOLDOWN

    def matches(self, code):
        return check_password(str(code).strip(), self.code_hash)
