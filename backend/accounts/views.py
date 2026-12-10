import logging

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import transaction
from rest_framework import permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import CODE_TTL, MAX_ATTEMPTS, EmailVerification
from .serializers import RegisterSerializer, UserSerializer


logger = logging.getLogger(__name__)


def send_code(user):
    """Баталгаажуулах код үүсгээд и-мэйлээр илгээнэ.

    Амжилттай бол (True, "") , алдаатай бол (False, шалтгаан) буцаана.
    Шалтгааныг log-д үргэлж бичнэ. Хариуд нь буцаахдаа зөвхөн
    EMAIL_DEBUG=true үед (Render дээр түр асаах оношилгооны горим).
    """
    code = EmailVerification.issue(user)
    minutes = int(CODE_TTL.total_seconds() // 60)
    try:
        send_mail(
            subject="Аялгуу — баталгаажуулах код",
            message=f"Сайн байна уу, {user.username}!\n\nТаны баталгаажуулах код: {code}\n\nКод {minutes} минутын дараа хүчингүй болно.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
        return True, ""
    except Exception as exc:
        logger.exception("Баталгаажуулах код илгээж чадсангүй (backend=%s)", settings.EMAIL_BACKEND)
        reason = f"{settings.EMAIL_BACKEND.rsplit('.', 1)[-1]}: {type(exc).__name__}: {exc}"
        return False, (reason if getattr(settings, "EMAIL_DEBUG", False) else "")


def send_failed_response(detail, reason, extra=None):
    """Илгээлт амжилтгүй болсныг нэг хэлбэрээр хариулна."""
    body = {"detail": f"{detail} [{reason}]" if reason else detail}
    body.update(extra or {})
    return Response(body, status=status.HTTP_503_SERVICE_UNAVAILABLE)


def session_response(user, http_status=status.HTTP_200_OK):
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "user": UserSerializer(user).data}, status=http_status)


def pending_user(email):
    """Баталгаажуулалт хүлээж буй (идэвхгүй) хэрэглэгч."""
    return (
        User.objects.filter(email__iexact=(email or "").strip(), is_active=False)
        .select_related("email_verification")
        .first()
    )


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    with transaction.atomic():
        user = serializer.save()
    # И-мэйлийг гүйлгээнээс гадуур илгээнэ: илгээлт удаашрах нь өгөгдлийн
    # сангийн гүйлгээг барьж байх ёсгүй.
    sent, reason = send_code(user)
    if not sent:
        return send_failed_response(
            "Баталгаажуулах код илгээхэд алдаа гарлаа. Түр хүлээгээд дахин илгээх товчийг дарна уу",
            reason,
            {"email": user.email},
        )
    return Response({"email": user.email}, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def verify(request):
    user = pending_user(request.data.get("email"))
    record = getattr(user, "email_verification", None) if user else None
    if record is None:
        return Response({"detail": "Баталгаажуулах бүртгэл олдсонгүй"}, status=status.HTTP_400_BAD_REQUEST)
    if record.expired:
        return Response({"detail": "Кодын хугацаа дууссан. Шинэ код авна уу"}, status=status.HTTP_400_BAD_REQUEST)
    if record.attempts >= MAX_ATTEMPTS:
        return Response({"detail": "Хэт олон буруу оролдлого. Шинэ код авна уу"}, status=status.HTTP_400_BAD_REQUEST)
    if not record.matches(request.data.get("code", "")):
        record.attempts += 1
        record.save(update_fields=["attempts"])
        return Response({"detail": "Код буруу байна"}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        user.is_active = True
        user.save(update_fields=["is_active"])
        record.delete()
    return session_response(user)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def resend(request):
    user = pending_user(request.data.get("email"))
    record = getattr(user, "email_verification", None) if user else None
    if record is not None and not record.can_resend:
        return Response({"detail": "Түр хүлээгээд дахин оролдоно уу"}, status=status.HTTP_429_TOO_MANY_REQUESTS)
    if user:
        sent, reason = send_code(user)
        if not sent:
            return send_failed_response("Код илгээхэд алдаа гарлаа. Түр хүлээгээд дахин оролдоно уу", reason)
    # И-мэйл бүртгэлтэй эсэхийг ил гаргахгүйн тулд үргэлж ижил хариу өгнө
    return Response({"detail": "Хэрэв энэ и-мэйл баталгаажуулалт хүлээж байгаа бол шинэ код илгээлээ"})


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login(request):
    identifier = (request.data.get("username") or "").strip()
    password = request.data.get("password")
    # И-мэйл эсвэл нэвтрэх нэрээр нэвтэрнэ
    account = (
        User.objects.filter(email__iexact=identifier).first() if "@" in identifier else None
    ) or User.objects.filter(username=identifier).first()
    username = account.username if account else identifier
    user = authenticate(username=username, password=password)
    if user:
        return session_response(user)
    # authenticate() идэвхгүй хэрэглэгчийг хүлээж авдаггүй — нууц үг зөв бол баталгаажуулах руу чиглүүлнэ
    pending = account if account and not account.is_active else None
    if pending and pending.check_password(password or ""):
        return Response(
            {"detail": "И-мэйлээ баталгаажуулна уу", "needs_verification": True, "email": pending.email},
            status=status.HTTP_403_FORBIDDEN,
        )
    return Response({"detail": "Нэр эсвэл нууц үг буруу"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)
