from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
<<<<<<< HEAD
    path("api/auth/", include("accounts.urls")),
    path("api/songs/", include("songs.urls")),
    path("api/game/", include("game.urls")),
=======
    path("api/", include("game.urls")),
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
