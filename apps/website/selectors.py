"""Read-only questions for the public school site.

Only the active school is ever resolved, and the page shows aggregate counts
and school-entered text — never a pupil, guardian or staff record.
"""

from apps.academics.selectors import current_session
from apps.classes.models import Level, SchoolClass
from apps.schools.models import Membership, School
from apps.students.models import Student

from .models import GalleryPhoto, NewsPost

# The home page shows previews; the dedicated pages list everything.
GALLERY_HOME_LIMIT = 6
NEWS_HOME_LIMIT = 3


def public_school(slug):
    """The active school whose public page lives at this slug, or None."""
    if not slug:
        return None
    return School.objects.filter(slug=slug, is_active=True).first()


def public_stats(school):
    """Real counts computed from the school's own records — no placeholders."""
    return {
        "students": (
            Student.objects.for_school(school)
            .filter(status=Student.Status.ACTIVE)
            .count()
        ),
        "teachers": (
            Membership.objects.filter(
                school=school, role=Membership.Role.TEACHER, is_active=True
            ).count()
        ),
        "classes": (
            SchoolClass.objects.for_school(school).filter(is_active=True).count()
        ),
    }


def public_programmes(school, admissions_open):
    """Each active level that has active classes, with its class range.

    e.g. {"name": "Primary", "classes_label": "Primary 1 to Primary 6",
    "admissions_open": True}. A level with no active classes is left out so
    the page never shows an empty programme card.
    """
    programmes = []
    levels = Level.objects.for_school(school).filter(is_active=True).order_by("order")
    for level in levels:
        names = list(
            SchoolClass.objects.for_school(school)
            .filter(level=level, is_active=True)
            .order_by("order")
            .values_list("name", flat=True)
        )
        if not names:
            continue
        label = names[0] if len(names) == 1 else f"{names[0]} to {names[-1]}"
        programmes.append(
            {"name": level.name, "classes_label": label, "admissions_open": admissions_open}
        )
    return programmes


def public_gallery(school):
    """Published gallery pictures of this school, newest first."""
    return GalleryPhoto.objects.for_school(school).filter(is_published=True)


def public_news(school):
    """Published news posts of this school, newest first."""
    return NewsPost.objects.for_school(school).filter(is_published=True)


def public_shell_context(school):
    """Template facts every public page needs for the shared header."""
    session = current_session(school)
    return {
        "school": school,
        "programmes": public_programmes(school, bool(session)),
        "has_gallery": public_gallery(school).exists(),
        "has_news": public_news(school).exists(),
        "has_contact": bool(school.address or school.phone or school.email),
    }


def public_home_context(school):
    """Everything the public home page shows, read from real school data."""
    session = current_session(school)
    gallery = list(public_gallery(school)[:GALLERY_HOME_LIMIT])
    news = list(public_news(school)[:NEWS_HOME_LIMIT])
    context = public_shell_context(school)
    context.update(
        {
            "stats": public_stats(school),
            "current_session": session,
            "gallery": gallery,
            "news": news,
        }
    )
    return context
