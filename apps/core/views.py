import logging

from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from apps.academics.selectors import current_or_last_period, current_session
from apps.schools.models import Membership
from apps.schools.selectors import active_memberships

from .selectors import (
    MANAGER_ROLES,
    bursar_dashboard,
    manager_dashboard,
    parent_dashboard,
    teacher_dashboard,
)


logger = logging.getLogger(__name__)


def home(request):
    return render(request, "core/home.html")


@never_cache
@require_safe
def health(request):
    """Liveness probe for Render and any uptime monitor.

    Public on purpose: a monitor has no session, so this cannot be behind a
    login. It returns two words and nothing else — no school data, no settings,
    no exception text — so being public leaks nothing. The database is checked
    because the deploy failures so far were exactly a wrong DATABASE_URL and a
    container that never finished booting; a probe that says "ok" while the
    database is unreachable would be worse than having none.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        # Log the real reason for the operator, tell the caller only "error".
        logger.exception("Health check failed: the database is unreachable")
        return JsonResponse({"status": "error", "database": "error"}, status=503)
    return JsonResponse({"status": "ok", "database": "ok"})


def _manager_presentation(data, school, session, period):
    """Small display strings for the manager page header and attention rows."""
    parts = [school.name]
    if session:
        parts.append(session.name)
        if period:
            parts.append(period.name)
    data["subtitle"] = " · ".join(parts)
    data["register_student_url"] = reverse("students:create")
    data["results_waiting_label"] = f"{data['results_waiting']} sheets"
    data["admissions_waiting_label"] = f"{data['admissions_waiting']}"
    data["attendance_missing_label"] = f"{data['attendance']['missing']} classes"
    return data


def _dashboard_for(role, school, membership, session, period):
    """Read-only dashboard data for this member's role. Every participating
    app is school-scoped, so nothing from another school can ever leak in."""
    if role == Membership.Role.BURSAR:
        return {"role_key": "bursar", **bursar_dashboard(school, period)}
    if role == Membership.Role.TEACHER:
        return {"role_key": "teacher", **teacher_dashboard(school, membership, period)}
    if role == Membership.Role.PARENT:
        return {"role_key": "parent", **parent_dashboard(school, membership, period)}
    if role in MANAGER_ROLES:
        return _manager_presentation(
            {"role_key": "manager", **manager_dashboard(school, period)},
            school, session, period,
        )
    # Student role (and anything not built yet): plain welcome only.
    return {"role_key": ""}


@login_required
def dashboard(request):
    count = active_memberships(request.user).count()

    if request.membership is None:
        if count > 1:
            return redirect("schools:choose")
        if request.user.is_superuser:
            return redirect("admin:index")
        return render(request, "core/no_access.html", status=403)

    session = current_session(request.school)
    period = current_or_last_period(session) if session else None
    context = {
        "has_multiple": count > 1,
        "session": session,
        "period": period,
        **_dashboard_for(
            request.membership.role, request.school, request.membership,
            session, period,
        ),
    }
    return render(request, "core/dashboard.html", context)
