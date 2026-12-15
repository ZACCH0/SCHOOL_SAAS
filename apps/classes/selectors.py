"""Questions about who teaches what, answered in one place.

Views and services ask these instead of repeating ClassTeacher queries, so the
"class assignment covers its sections, section assignment is exact" rule cannot
drift between features.
"""

from django.db.models import Q

from .models import ClassTeacher


def is_form_teacher(membership, *, school_class, section=None, session):
    """True when this membership is the form teacher for the class and session.

    A class-level assignment covers every section of that class. A section-level
    assignment only covers that one section. With no section given, any
    assignment for the class counts (this is the register rule attendance uses).
    """
    if membership is None or school_class is None or session is None:
        return False
    assignments = ClassTeacher.objects.for_school(membership.school).filter(
        teacher=membership,
        session=session,
        school_class=school_class,
    )
    if section is not None:
        assignments = assignments.filter(Q(section__isnull=True) | Q(section=section))
    return assignments.exists()
