from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/songs/", include("songs.urls")),
    path("api/game/", include("game.urls")),
]

# Хэрэглэгчийн файлууд (дууны зураг г.м). Django-гийн static() туслах нь зөвхөн
# DEBUG=True үед ажилладаг тул production-д гараар нэмнэ — эс бөгөөс /media/ 404 өгнө.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns += [
        re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    ]

# React-ийн SPA: дээрх бусад замд таараагүй бүх хүсэлтийг index.html рүү өгнө,
# ингэснээр /leaderboard, /room/ABC гэх мэт замыг шинээр ачаалахад 404 гарахгүй.
# frontend/dist байхгүй (build хийгээгүй) үед энэ замыг огт бүртгэхгүй.
if (settings.BASE_DIR.parent / "frontend" / "dist" / "index.html").is_file():
    urlpatterns += [re_path(r"^(?!api/|admin/|media/|static/|ws/).*$", TemplateView.as_view(template_name="index.html"))]
