from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.register),
    path("verify/", views.verify),
    path("resend/", views.resend),
    path("login/", views.login),
    path("me/", views.me),
]
