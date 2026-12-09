from django.urls import path

from . import views

urlpatterns = [
    path("categories/", views.category_list),
    path("games/", views.start_game),
    path("games/<uuid:session_id>/round/", views.current_round),
    path("games/<uuid:session_id>/answer/", views.answer),
    path("leaderboard/", views.leaderboard),
]
