import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# backend/.env файлаас нууц тохиргоог уншина (git-д орохгүй)
_env_file = BASE_DIR / ".env"
if _env_file.exists():
    for _line in _env_file.read_text(encoding="utf-8").splitlines():
        _key, _sep, _value = _line.partition("=")
        if _sep and not _line.lstrip().startswith("#"):
            os.environ.setdefault(_key.strip(), _value.strip().strip('"'))

def _env_bool(key, default):
    return os.environ.get(key, str(default)).strip().lower() in ("1", "true", "yes", "on")


# Production-д SECRET_KEY, DEBUG, ALLOWED_HOSTS-ийг орчны хувьсагчаар өгнө.
# Локал дээр хувьсагч байхгүй бол өмнөх хөгжүүлэлтийн утгууд хэвээр ажиллана.
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
DEBUG = _env_bool("DEBUG", True)

ALLOWED_HOSTS = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h.strip()]
# Render нь үйлчилгээний домэйныг RENDER_EXTERNAL_HOSTNAME-ээр автоматаар өгдөг
_render_host = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if _render_host:
    ALLOWED_HOSTS.append(_render_host)
if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ["*"] if DEBUG else []

# HTTPS-ийн ард (Render) ажиллахад шаардлагатай
CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS if h != "*"]
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    # HSTS нь хөтөч дээр хадгалагддаг тул буцаахад хэцүү. Эхэндээ унтраалттай;
    # домэйн тань HTTPS дээр тогтвортой ажиллаж байгаад итгэлтэй болсны дараа
    # SECURE_HSTS_SECONDS=31536000 гэж орчны хувьсагчаар асаана.
    SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "0"))

INSTALLED_APPS = [
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework.authtoken",
    "corsheaders",
    "channels",
    "accounts",
    "songs",
    "game",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # React-ийн build хийсэн index.html-ийг эндээс олно (доорх FRONTEND_DIST)
        "DIRS": [BASE_DIR.parent / "frontend" / "dist"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# Render Postgres нь DATABASE_URL өгдөг — байвал түүнийг нь эн тэргүүнд ашиглана.
_database_url = os.environ.get("DATABASE_URL")
if _database_url:
    import dj_database_url

    DATABASES = {"default": dj_database_url.parse(_database_url, conn_max_age=600, ssl_require=not DEBUG)}
# .env дэх DB_ENGINE=postgres бол PostgreSQL, өөр тохиолдолд SQLite ашиглана.
elif os.environ.get("DB_ENGINE", "sqlite").lower() in ("postgres", "postgresql"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("DB_NAME", "duu_taah"),
            "USER": os.environ.get("DB_USER", "postgres"),
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
            "PORT": os.environ.get("DB_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# Хөгжүүлэлтэд in-memory. Production дээр channels_redis ашиглана.
CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "mn"
TIME_ZONE = "Asia/Ulaanbaatar"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
# React-ийн build (frontend/dist) -ийг Django өөрөө түгээнэ — нэг үйлчилгээ, CORS шаардахгүй.
FRONTEND_DIST = BASE_DIR.parent / "frontend" / "dist"
STATICFILES_DIRS = [FRONTEND_DIST] if FRONTEND_DIST.is_dir() else []
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Windows-ийн терминал кирилл үсэг хэвлэхэд унахгүй байх (console и-мэйл)
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

from email.utils import formataddr  # noqa: E402

# ---------------------------------------------------------------- И-мэйл
# Баталгаажуулах код илгээх 3 горим. Орчны хувьсагчаар автоматаар сонгогдоно:
#
#  1) HTTPS API (Resend / Brevo)  — RESEND_API_KEY эсвэл BREVO_API_KEY байвал.
#     ⚠ Render-ийн ҮНЭГҮЙ (free) plan дээр ЗӨВХӨН ЭНЭ ажиллана: Render free
#     web service нь гадагш чиглэсэн SMTP порт (25/465/587)-ыг хаасан тул
#     Gmail SMTP холболт timeout болдог. HTTPS API нь 443 порт ашигладаг.
#  2) SMTP — EMAIL_HOST_USER + EMAIL_HOST_PASSWORD байвал (локал хөгжүүлэлт,
#     эсвэл Render-ийн төлбөртэй instance дээр).
#  3) Console — аль нь ч байхгүй бол код зөвхөн log дээр хэвлэгдэнэ.
#
# Бүх утгыг Render > Dashboard > Environment дээр, локал дээр backend/.env-д
# бичнэ. Жишээг backend/.env.example-аас харна уу.
RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "").strip()
BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "").strip()

EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com").strip()
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "").strip()
# Gmail-ийн App Password-ийг "xxxx xxxx xxxx xxxx" хэлбэрээр хуулдаг тул
# хоосон зайг нь авч хаяна.
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "").replace(" ", "").strip()
# 465 бол SSL, бусад тохиолдолд (587) STARTTLS. EMAIL_USE_SSL/TLS-ээр дарж болно.
_use_ssl_default = "true" if EMAIL_PORT == 465 else "false"
EMAIL_USE_SSL = os.environ.get("EMAIL_USE_SSL", _use_ssl_default).lower() in ("1", "true", "yes")
EMAIL_USE_TLS = (
    os.environ.get("EMAIL_USE_TLS", "false" if EMAIL_USE_SSL else "true").lower() in ("1", "true", "yes")
    and not EMAIL_USE_SSL
)
# Timeout байхгүй бол SMTP хаалттай орчинд хүсэлт мөнхөд өлгөөтэй үлддэг.
EMAIL_TIMEOUT = int(os.environ.get("EMAIL_TIMEOUT", "20"))
# Оношилгоо: и-мэйл илгээж чадаагүй шалтгааныг (ямар backend, ямар алдаа,
# API-гийн хариу) дэлгэц дээрх мэдэгдэлд хамт харуулна. Render-ийн үнэгүй
# plan дээр shell байхгүй тул өөрөөр оношлоход хэцүү учраас ОДООГООР
# АСААЛТТАЙ. И-мэйл явдаг болсны дараа Render > Environment дээр
# EMAIL_DEBUG=false болгож унтраана уу (эцсийн хэрэглэгчид системийн
# дотоод алдаа харагдахгүй байх нь зөв).
EMAIL_DEBUG = os.environ.get("EMAIL_DEBUG", "true").lower() in ("1", "true", "yes")

if RESEND_API_KEY or BREVO_API_KEY:
    _default_backend = "config.email_backends.HttpApiEmailBackend"
elif EMAIL_HOST_USER and EMAIL_HOST_PASSWORD:
    _default_backend = "django.core.mail.backends.smtp.EmailBackend"
else:
    _default_backend = "django.core.mail.backends.console.EmailBackend"
EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND", _default_backend)

# Илгээгч хаяг. Дараалал:
#   1) DEFAULT_FROM_EMAIL  ("Нэр <хаяг>" бүтэн хэлбэр)
#   2) BREVO_SENDER_EMAIL / BREVO_SENDER_NAME  (Brevo-гийн нэр томьёонд дассан
#      хүмүүст зориулав — Brevo дээр баталгаажуулсан илгээгчээ бичнэ)
#   3) RESEND_SENDER_EMAIL / RESEND_SENDER_NAME
#   4) SMTP-ийн хэрэглэгчийн хаяг
# ⚠ Энэ хаяг тухайн үйлчилгээн дээр БАТАЛГААЖСАН байх ёстой, эс бөгөөс
#   Brevo 400 "sender email is invalid" гэж буцаана.
_sender_name = (
    os.environ.get("BREVO_SENDER_NAME", "") or os.environ.get("RESEND_SENDER_NAME", "")
).strip() or "Аялгуу"
_sender_email = (
    os.environ.get("BREVO_SENDER_EMAIL", "")
    or os.environ.get("RESEND_SENDER_EMAIL", "")
    or os.environ.get("EMAIL_SENDER_EMAIL", "")
    or EMAIL_HOST_USER
).strip()
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "").strip() or (
    formataddr((_sender_name, _sender_email)) if _sender_email else "Аялгуу <onboarding@resend.dev>"
)
SERVER_EMAIL = DEFAULT_FROM_EMAIL

# Production дээр и-мэйлийн тохиргоо дутуу бол бүртгэл чимээгүйхэн тасардаг:
# код илгээгдэхийн оронд log руу хэвлэгдэж, хэрэглэгч хэзээ ч баталгаажуулж
# чадахгүй. Тиймээс эхлэхдээ анхааруулна.
if not DEBUG:
    # Deploy log дээр ямар горимоор ажиллаж байгааг харуулна (нууц утга хэвлэхгүй).
    print(
        f"И-МЭЙЛ: backend={EMAIL_BACKEND.rsplit('.', 1)[-1]} "
        f"илгээгч={DEFAULT_FROM_EMAIL} "
        f"brevo_key={'бий' if BREVO_API_KEY else 'алга'} "
        f"resend_key={'бий' if RESEND_API_KEY else 'алга'}",
        file=sys.stderr,
    )
    if EMAIL_BACKEND.endswith("console.EmailBackend"):
        print(
            "АНХААР: И-мэйлийн тохиргоо хоосон байна — баталгаажуулах код "
            "ИЛГЭЭГДЭХГҮЙ (зөвхөн log дээр хэвлэгдэнэ). Render > Environment "
            "дээр RESEND_API_KEY (эсвэл BREVO_API_KEY) бөглөнө үү.",
            file=sys.stderr,
        )
    elif EMAIL_BACKEND.endswith("smtp.EmailBackend"):
        print(
            "АНХААР: SMTP горимд байна. Render-ийн ҮНЭГҮЙ plan дээр SMTP порт "
            "(25/465/587) хаалттай тул код илгээгдэхгүй. RESEND_API_KEY эсвэл "
            "BREVO_API_KEY ашиглана уу.",
            file=sys.stderr,
        )

# Нэг үйлчилгээ дээр frontend+backend хамт явбал CORS огт хэрэггүй.
# Тусад нь байршуулбал CORS_ALLOWED_ORIGINS орчны хувьсагчид таслалаар жагсаана.
CORS_ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()] or [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# Нэвтрээгүй ч тоглож болно (AllowAny), гэхдээ токен илгээсэн бол
# request.user бөглөгдөж, оноо нь тухайн хэрэглэгч дээр бүртгэгдэнэ.
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
}

# Тоглоомын тохиргоо
GAME_ROUNDS = 10          # Нэг тоглоомд хэдэн дуу
GAME_OPTIONS = 4          # Хэдэн сонголт харуулах
GAME_ROUND_SECONDS = 20   # Нэг дууг таах хугацаа
GAME_MAX_POINTS = 1000    # Хурдан хариулбал авах дээд оноо
