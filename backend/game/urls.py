from django.urls import path

<<<<<<< HEAD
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
=======
from . import views

urlpatterns = [
    path("categories/", views.category_list),
    path("games/", views.start_game),
    path("games/<uuid:session_id>/round/", views.current_round),
    path("games/<uuid:session_id>/answer/", views.answer),
    path("leaderboard/", views.leaderboard),
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
]
