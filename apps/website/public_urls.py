from django.urls import path

from . import views

app_name = "public"

urlpatterns = [
    path("", views.school_home, name="home"),
    path("admissions/", views.public_admissions_page, name="admissions"),
    path("gallery/", views.public_gallery_page, name="gallery"),
    path("news/", views.public_news_page, name="news"),
]
