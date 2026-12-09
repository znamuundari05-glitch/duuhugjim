import re
from datetime import timedelta

from django.contrib.auth.models import User
from django.core import mail
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import EmailVerification


class EmailVerificationTests(APITestCase):
    def register(self, **extra):
        data = {"username": "bat", "email": "Bat@Example.com", "password": "secret123", **extra}
        return self.client.post("/api/auth/register/", data, format="json")

    def sent_code(self):
        return re.search(r"\b(\d{6})\b", mail.outbox[-1].body).group(1)

    def test_register_sends_code_and_user_is_inactive(self):
        res = self.register()
        self.assertEqual(res.status_code, 201)
        self.assertNotIn("token", res.data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["bat@example.com"])
        self.assertFalse(User.objects.get(username="bat").is_active)

    def test_verify_with_correct_code_activates_and_logs_in(self):
        self.register()
        res = self.client.post("/api/auth/verify/", {"email": "bat@example.com", "code": self.sent_code()}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertIn("token", res.data)
        self.assertTrue(User.objects.get(username="bat").is_active)
        self.assertFalse(EmailVerification.objects.exists())

    def test_wrong_code_is_rejected_and_attempts_are_limited(self):
        self.register()
        code = self.sent_code()
        wrong = "000000" if code != "000000" else "111111"
        for _ in range(5):
            res = self.client.post("/api/auth/verify/", {"email": "bat@example.com", "code": wrong}, format="json")
            self.assertEqual(res.status_code, 400)
        # 5 буруу оролдлогын дараа зөв код ч хүлээж авахгүй
        res = self.client.post("/api/auth/verify/", {"email": "bat@example.com", "code": code}, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertFalse(User.objects.get(username="bat").is_active)

    def test_expired_code_is_rejected(self):
        self.register()
        EmailVerification.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        res = self.client.post("/api/auth/verify/", {"email": "bat@example.com", "code": self.sent_code()}, format="json")
        self.assertEqual(res.status_code, 400)

    def test_login_before_verification_asks_to_verify(self):
        self.register()
        res = self.client.post("/api/auth/login/", {"username": "bat", "password": "secret123"}, format="json")
        self.assertEqual(res.status_code, 403)
        self.assertTrue(res.data["needs_verification"])
        bad = self.client.post("/api/auth/login/", {"username": "bat", "password": "wrong"}, format="json")
        self.assertEqual(bad.status_code, 400)

    def test_resend_respects_cooldown(self):
        self.register()
        res = self.client.post("/api/auth/resend/", {"email": "bat@example.com"}, format="json")
        self.assertEqual(res.status_code, 429)
        EmailVerification.objects.update(sent_at=timezone.now() - timedelta(minutes=2))
        res = self.client.post("/api/auth/resend/", {"email": "bat@example.com"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(mail.outbox), 2)

    def test_duplicate_email_is_rejected(self):
        self.register()
        res = self.register(username="bold", email="bat@example.com")
        self.assertEqual(res.status_code, 400)
        self.assertIn("email", res.data)


class EmailLoginTests(APITestCase):
    def test_login_with_email_or_username(self):
        User.objects.create_user("bat", "Bat@Mail.com", "secret1")
        for identifier in ("bat", "bat@mail.com", "BAT@MAIL.COM"):
            res = self.client.post("/api/auth/login/", {"username": identifier, "password": "secret1"})
            self.assertEqual(res.status_code, 200, identifier)
        res = self.client.post("/api/auth/login/", {"username": "bat@mail.com", "password": "wrong"})
        self.assertEqual(res.status_code, 400)
