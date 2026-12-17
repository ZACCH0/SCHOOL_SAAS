from django.urls import path

from . import views

app_name = "website"

urlpatterns = [
    path("", views.settings_page, name="settings"),
    path("gallery/", views.gallery_page, name="gallery"),
    path("gallery/<int:pk>/edit/", views.gallery_edit, name="gallery_edit"),
    path("news/", views.news_page, name="news"),
    path("news/new/", views.news_create, name="news_create"),
    path("news/<int:pk>/edit/", views.news_edit, name="news_edit"),
]
