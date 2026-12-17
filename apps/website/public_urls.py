from django.urls import path

from . import views

app_name = "public"

urlpatterns = [
    path("", views.school_home, name="home"),
]
