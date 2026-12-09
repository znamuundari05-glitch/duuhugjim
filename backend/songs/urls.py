from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("", views.SongViewSet, basename="song")

urlpatterns = [
    path("search/", views.search),
    path("stats/", views.stats),
] + router.urls
