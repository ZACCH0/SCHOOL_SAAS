"""Pupil photos: the office, or the form teacher of that class. Nobody else.

A child's face is personal data, so teaching one subject to the class is not
enough, and a section-level assignment must not reach another section.
"""

from datetime import date

import pytest
from django.core.exceptions import PermissionDenied, ValidationError

from apps.audit.models import AuditLog
from apps.classes.models import ClassTeacher, Level, SchoolClass, Section
from apps.schools.models import Membership

from .models import Student
from .services import set_student_photo

Role = Membership.Role


@pytest.fixture
def level(school_a):
    return Level.objects.create(school=school_a, name="Primary", order=1)


@pytest.fixture
def school_class(school_a, level):
    return SchoolClass.objects.create(
        school=school_a, level=level, name="Primary 3", order=3
    )


@pytest.fixture
def section_a(school_a, school_class):
    return Section.objects.create(school=school_a, school_class=school_class, name="A")


@pytest.fixture
def section_b(school_a, school_class):
    return Section.objects.create(school=school_a, school_class=school_class, name="B")


@pytest.fixture
def pupil(school_a, school_class, section_b):
    return Student.objects.create(
        school=school_a,
        first_name="Ade",
        last_name="Ogunlesi",
        sex="male",
        date_of_birth=date(2018, 3, 5),
        admission_number="FSS/2026/001",
        current_class=school_class,
        current_section=section_b,
    )


@pytest.fixture
def session(school_a, make_session):
    return make_session(school_a, name="2026/2027", current=True)


@pytest.fixture
def class_teacher(school_a, make_member, school_class, session):
    member = make_member(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=school_class, session=session, teacher=member
    )
    return member


@pytest.mark.django_db
def test_owner_sets_a_pupil_photo_and_it_is_audited(
    school_a, pupil, make_request, make_photo
):
    request = make_request(school_a, Role.OWNER)

    set_student_photo(request, pupil, make_photo())

    pupil.refresh_from_db()
    assert pupil.photo.name.startswith("photos/students/")
    assert AuditLog.objects.filter(action="students.photo_changed").exists()


@pytest.mark.django_db
def test_the_form_teacher_may_set_it(
    school_a, pupil, class_teacher, make_request, make_photo
):
    request = make_request(school_a, Role.TEACHER, member=class_teacher)

    set_student_photo(request, pupil, make_photo())

    pupil.refresh_from_db()
    assert pupil.photo


@pytest.mark.django_db
def test_a_form_teacher_of_another_class_may_not(
    school_a, pupil, level, session, make_member, make_request, make_photo
):
    other_class = SchoolClass.objects.create(
        school=school_a, level=level, name="Primary 4", order=4
    )
    outsider = make_member(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=other_class, session=session, teacher=outsider
    )
    request = make_request(school_a, Role.TEACHER, member=outsider)

    with pytest.raises(PermissionDenied):
        set_student_photo(request, pupil, make_photo())

    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
def test_a_section_teacher_does_not_reach_another_section(
    school_a, pupil, make_member, school_class, section_a, session, make_request, make_photo
):
    """Pupil is in section B; the teacher is form teacher of section A only."""
    teacher = make_member(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a,
        school_class=school_class,
        section=section_a,
        session=session,
        teacher=teacher,
    )
    request = make_request(school_a, Role.TEACHER, member=teacher)

    with pytest.raises(PermissionDenied):
        set_student_photo(request, pupil, make_photo())


@pytest.mark.django_db
def test_a_parent_may_not_set_a_pupil_photo(
    school_a, pupil, make_request, make_photo
):
    request = make_request(school_a, Role.PARENT)

    with pytest.raises(PermissionDenied):
        set_student_photo(request, pupil, make_photo())

    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
def test_another_schools_owner_cannot_touch_the_pupil(
    school_a, school_b, pupil, make_request, make_photo
):
    request = make_request(school_b, Role.OWNER)

    with pytest.raises(PermissionDenied):
        set_student_photo(request, pupil, make_photo())

    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
def test_a_teacher_with_no_current_session_is_refused(
    school_a, pupil, make_member, make_request, make_photo
):
    request = make_request(school_a, Role.TEACHER)

    with pytest.raises(PermissionDenied):
        set_student_photo(request, pupil, make_photo())


@pytest.mark.django_db
def test_an_oversized_pupil_photo_is_refused(school_a, pupil, make_request):
    from django.core.files.uploadedfile import SimpleUploadedFile

    request = make_request(school_a, Role.OWNER)
    oversized = SimpleUploadedFile(
        "huge.jpg", b"0" * (2 * 1024 * 1024 + 1), content_type="image/jpeg"
    )

    with pytest.raises(ValidationError):
        set_student_photo(request, pupil, oversized)

    pupil.refresh_from_db()
    assert not pupil.photo
