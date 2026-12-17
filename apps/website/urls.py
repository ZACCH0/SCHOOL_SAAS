from django.urls import path

from . import views

app_name = "website"

urlpatterns = [
    path("", views.settings_page, name="settings"),
    path("gallery/", views.gallery_page, name="gallery"),
    path("gallery/<int:pk>/edit/", views.gallery_edit, name="gallery_edit"),
]
