"""The pupil pen badge on the attendance register.

T20b showed the badge only on the pupil page, which is closed to teachers, so
a form teacher (allowed to change a photo) had no page to use that permission
on. The register is where form teachers already work. These tests prove the
badge appears only for the right person and that an upload from the register
comes back to the register with a message, never to a 403 page.
"""

from datetime import date

import pytest
from django.urls import reverse

from apps.audit.models import AuditLog
from apps.classes.models import ClassTeacher, Level, SchoolClass, Section
from apps.schools.models import Membership
from apps.students.models import Student

from .models import AttendanceRecord, AttendanceSession

Role = Membership.Role
DAY = date(2026, 11, 4)


@pytest.fixture
def level(school_a):
    return Level.objects.create(school=school_a, name="Primary", order=1)


@pytest.fixture
def klass(school_a, level):
    return SchoolClass.objects.create(school=school_a, level=level, name="Primary 3", order=3)


@pytest.fixture
def section(school_a, klass):
    return Section.objects.create(school=school_a, school_class=klass, name="A")


@pytest.fixture
def session(school_a, make_session):
    return make_session(school_a, name="2026/2027", current=True)


@pytest.fixture
def pupil(school_a, klass, section):
    return Student.objects.create(
        school=school_a, first_name="Ade", last_name="Ogunlesi", sex="male",
        date_of_birth=date(2018, 3, 5), admission_number="FSS/2026/001",
        current_class=klass, current_section=section,
    )


@pytest.fixture
def register(school_a, klass, section, session, pupil):
    reg = AttendanceSession.objects.create(
        school=school_a, school_class=klass, section=section, date=DAY, session=session,
    )
    AttendanceRecord.objects.create(
        school=school_a, register=reg, student=pupil,
        status=AttendanceRecord.Status.PRESENT,
    )
    return reg


def _register_url(register):
    return reverse("attendance:register", args=[register.pk])


def _photo_url(pupil):
    return reverse("students:photo", args=[pupil.pk])


@pytest.mark.django_db
def test_the_form_teacher_sees_the_badge_on_the_register(
    client, school_a, klass, session, pupil, register, login_as
):
    teacher = login_as(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=klass, session=session, teacher=teacher
    )

    response = client.get(_register_url(register))
    content = response.content.decode()

    assert response.status_code == 200
    assert f'action="{_photo_url(pupil)}"' in content
    assert 'name="next"' in content


@pytest.mark.django_db
def test_the_school_office_sees_the_badge_on_the_register(
    client, school_a, pupil, register, login_as
):
    login_as(school_a, Role.OWNER)

    content = client.get(_register_url(register)).content.decode()

    assert f'action="{_photo_url(pupil)}"' in content


@pytest.mark.django_db
def test_a_teacher_who_is_not_the_form_teacher_sees_no_badge(
    client, school_a, pupil, register, login_as
):
    login_as(school_a, Role.TEACHER)

    response = client.get(_register_url(register))

    assert response.status_code == 200
    assert _photo_url(pupil) not in response.content.decode()


@pytest.mark.django_db
def test_a_section_form_teacher_of_another_section_sees_no_badge(
    client, school_a, klass, session, pupil, register, login_as
):
    other_section = Section.objects.create(school=school_a, school_class=klass, name="B")
    teacher = login_as(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=klass, section=other_section,
        session=session, teacher=teacher,
    )

    content = client.get(_register_url(register)).content.decode()

    assert _photo_url(pupil) not in content


@pytest.mark.django_db
def test_no_badge_when_there_is_no_current_session(
    client, school_a, klass, session, pupil, register, login_as
):
    teacher = login_as(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=klass, session=session, teacher=teacher
    )
    session.is_current = False
    session.save(update_fields=["is_current"])

    response = client.get(_register_url(register))

    assert response.status_code == 200
    assert _photo_url(pupil) not in response.content.decode()


@pytest.mark.django_db
def test_the_form_teacher_uploads_from_the_register_and_returns_to_it(
    client, school_a, klass, session, pupil, register, login_as, make_photo
):
    teacher = login_as(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=klass, session=session, teacher=teacher
    )

    response = client.post(
        reverse("students:photo", args=[pupil.pk]),
        {"photo": make_photo(), "next": _register_url(register)},
        follow=True,
    )

    assert response.status_code == 200
    assert response.redirect_chain[-1][0] == _register_url(register)
    assert b"Photo updated." in response.content
    assert f'action="{_photo_url(pupil)}"' in response.content.decode()
    pupil.refresh_from_db()
    assert pupil.photo
    assert AuditLog.objects.filter(action="students.photo_changed").exists()


@pytest.mark.django_db
def test_a_failed_upload_returns_to_the_register_with_the_message(
    client, school_a, klass, session, pupil, register, login_as
):
    teacher = login_as(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=klass, session=session, teacher=teacher
    )

    response = client.post(
        reverse("students:photo", args=[pupil.pk]),
        {"next": _register_url(register)},
        follow=True,
    )

    assert b"Choose a photo first." in response.content
    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
@pytest.mark.parametrize(
    "target",
    [
        "https://evil.example/steal",
        "//evil.example/steal",
        "javascript:alert(1)",
        "/\\evil.example/steal",
    ],
)
def test_an_offsite_next_is_ignored(
    client, school_a, pupil, login_as, make_photo, target
):
    login_as(school_a, Role.OWNER)

    response = client.post(
        reverse("students:photo", args=[pupil.pk]),
        {"photo": make_photo(), "next": target},
    )

    assert response.status_code == 302
    assert response.url == reverse("students:detail", args=[pupil.pk])


@pytest.mark.django_db
def test_a_non_form_teacher_cannot_upload_even_with_a_register_next(
    client, school_a, pupil, register, login_as, make_photo
):
    login_as(school_a, Role.TEACHER)

    response = client.post(
        reverse("students:photo", args=[pupil.pk]),
        {"photo": make_photo(), "next": _register_url(register)},
    )

    assert response.status_code == 403
    pupil.refresh_from_db()
    assert not pupil.photo
