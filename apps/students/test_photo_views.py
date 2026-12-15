"""Pupil photo upload through the browser, and the pen badge on the pupil page.

The service tests prove the permission rules. These prove that the page shows
the badge only where an upload is possible, and that the upload URL cannot be
reached by another school.
"""

from datetime import date

import pytest
from django.urls import reverse

from apps.classes.models import ClassTeacher, Level, SchoolClass, Section
from apps.schools.models import Membership

from .models import Student

Role = Membership.Role


@pytest.fixture
def level(school_a):
    return Level.objects.create(school=school_a, name="Primary", order=1)


@pytest.fixture
def school_class(school_a, level):
    return SchoolClass.objects.create(school=school_a, level=level, name="Primary 3", order=3)


@pytest.fixture
def section_a(school_a, school_class):
    return Section.objects.create(school=school_a, school_class=school_class, name="A")


@pytest.fixture
def pupil(school_a, school_class, section_a):
    return Student.objects.create(
        school=school_a,
        first_name="Ade",
        last_name="Ogunlesi",
        sex="male",
        date_of_birth=date(2018, 3, 5),
        admission_number="FSS/2026/001",
        current_class=school_class,
        current_section=section_a,
    )


@pytest.fixture
def session(school_a, make_session):
    return make_session(school_a, name="2026/2027", current=True)


@pytest.mark.django_db
def test_the_owner_sees_the_pen_badge_on_the_pupil_page(
    client, school_a, pupil, login_as
):
    login_as(school_a, Role.OWNER)

    response = client.get(reverse("students:detail", args=[pupil.pk]))

    assert response.status_code == 200
    assert b"data-photo-input" in response.content
    assert reverse("students:photo", args=[pupil.pk]) in response.content.decode()


@pytest.mark.django_db
def test_a_parent_cannot_open_the_pupil_page_at_all(client, school_a, pupil, login_as):
    """No page means no badge, and no way to learn a pupil's id works here."""
    login_as(school_a, Role.PARENT)

    assert client.get(reverse("students:detail", args=[pupil.pk])).status_code == 403


@pytest.mark.django_db
def test_the_owner_uploads_a_photo_for_a_pupil(
    client, school_a, pupil, login_as, make_photo
):
    login_as(school_a, Role.OWNER)

    response = client.post(
        reverse("students:photo", args=[pupil.pk]), {"photo": make_photo()}
    )

    assert response.status_code == 302
    assert response.url == reverse("students:detail", args=[pupil.pk])
    pupil.refresh_from_db()
    assert pupil.photo


@pytest.mark.django_db
def test_a_parents_upload_is_refused(
    client, school_a, pupil, login_as, make_photo
):
    login_as(school_a, Role.PARENT)

    response = client.post(
        reverse("students:photo", args=[pupil.pk]), {"photo": make_photo()}
    )

    assert response.status_code == 403
    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
def test_another_schools_admin_gets_not_found(
    client, school_a, school_b, pupil, login_as, make_photo
):
    login_as(school_b)

    response = client.post(
        reverse("students:photo", args=[pupil.pk]), {"photo": make_photo()}
    )

    assert response.status_code == 404
    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
def test_the_form_teacher_may_upload(
    client, school_a, pupil, school_class, session, login_as, make_photo
):
    """The rule the owner chose: office plus the class teacher, nobody else."""
    teacher = login_as(school_a, Role.TEACHER)
    ClassTeacher.objects.create(
        school=school_a, school_class=school_class, session=session, teacher=teacher
    )

    response = client.post(
        reverse("students:photo", args=[pupil.pk]), {"photo": make_photo()}
    )

    assert response.status_code == 302
    pupil.refresh_from_db()
    assert pupil.photo


@pytest.mark.django_db
def test_a_teacher_who_is_not_the_class_teacher_is_refused(
    client, school_a, pupil, session, login_as, make_photo
):
    login_as(school_a, Role.TEACHER)

    response = client.post(
        reverse("students:photo", args=[pupil.pk]), {"photo": make_photo()}
    )

    assert response.status_code == 403
    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
def test_a_pupil_photo_upload_rejects_get_requests(client, school_a, pupil, login_as):
    login_as(school_a, Role.OWNER)

    assert client.get(reverse("students:photo", args=[pupil.pk])).status_code == 405


@pytest.mark.django_db
def test_no_file_chosen_shows_a_message(client, school_a, pupil, login_as):
    login_as(school_a, Role.OWNER)

    response = client.post(reverse("students:photo", args=[pupil.pk]), {}, follow=True)

    assert b"Choose a photo first." in response.content
    pupil.refresh_from_db()
    assert not pupil.photo


@pytest.mark.django_db
def test_an_anonymous_upload_is_sent_to_the_login_page(client, pupil):
    response = client.post(reverse("students:photo", args=[pupil.pk]), {})

    assert response.status_code == 302
    assert reverse("accounts:login") in response.url


@pytest.mark.django_db
def test_a_bursar_is_refused(client, school_a, pupil, login_as, make_photo):
    """The bursar handles money, not children's records."""
    login_as(school_a, Role.BURSAR)

    response = client.post(
        reverse("students:photo", args=[pupil.pk]), {"photo": make_photo()}
    )

    assert response.status_code == 403
    pupil.refresh_from_db()
    assert not pupil.photo
