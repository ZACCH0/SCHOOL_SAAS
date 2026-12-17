from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("school/", include("apps.schools.urls")),
    path("classes/", include("apps.classes.urls")),
    path("subjects/", include("apps.subjects.urls")),
    path("students/", include("apps.students.urls")),
    path("admissions/", include("apps.admissions.urls")),
    path("attendance/", include("apps.attendance.urls")),
    path("fees/", include("apps.fees.urls")),
    path("results/", include("apps.results.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("announcements/", include("apps.announcements.urls")),
    path("timetable/", include("apps.timetable.urls")),
    path("audit/", include("apps.audit.urls")),
    path("documents/", include("apps.documents.urls")),
    path("website/", include("apps.website.urls")),
    path("schools/<slug:slug>/", include("apps.website.public_urls")),
    path("portal/", include("apps.portal.urls")),
    path("api/v1/", include("apps.api.urls")),
    path("", include("apps.core.urls")),
]

if settings.DEBUG:
    # Development only: serve uploaded files (documents, profile photos) from
    # MEDIA_ROOT so they display locally. In production files live in the
    # private B2 bucket, handed out as short-lived signed URLs, and documents
    # are still only downloadable through their permission-checked view.
    # Django disables this helper when DEBUG is False.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
