from django.urls import path

from . import solo_views, views

urlpatterns = [
    # Ганцаарчилсан горим
    path("play/start/", solo_views.start),
    path("play/<uuid:session_id>/", solo_views.detail),
    path("play/<uuid:session_id>/audio/", solo_views.audio),
    path("play/<uuid:session_id>/guess/", solo_views.guess),
    path("leaderboard/", solo_views.leaderboard),
    # Олон хүнтэй өрөө
    path("rooms/", views.RoomListCreateView.as_view()),
    path("rooms/<str:code>/", views.RoomDetailView.as_view()),
    path("rooms/<str:code>/join/", views.join_room),
]
