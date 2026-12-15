"""The profile page and the own-photo upload, through the real request stack.

Service tests already cover the resize and the rules. These tests check the
things only a view can get wrong: who may open the page, that the upload is
POST only, and that the person sees a message rather than an error page.
"""

import pytest
from django.urls import reverse

from apps.audit.models import AuditLog
from apps.schools.models import Membership

Role = Membership.Role


def test_profile_requires_login(client):
    response = client.get(reverse("accounts:profile"))

    assert response.status_code == 302
    assert reverse("accounts:login") in response.url


@pytest.mark.django_db
def test_a_teacher_opens_their_own_profile(client, school_a, login_as):
    member = login_as(school_a, Role.TEACHER)

    response = client.get(reverse("accounts:profile"))

    assert response.status_code == 200
    assert member.user.get_username() in response.content.decode()
    assert response.context["photo_url"] == reverse("accounts:photo")


@pytest.mark.django_db
def test_a_user_with_no_school_is_refused(client, django_user_model):
    user = django_user_model.objects.create_user("lonely", password="S3cure-pass!")
    client.force_login(user)

    assert client.get(reverse("accounts:profile")).status_code == 403


@pytest.mark.django_db
def test_uploading_a_photo_saves_it_and_confirms(client, school_a, login_as, make_photo):
    member = login_as(school_a)

    response = client.post(reverse("accounts:photo"), {"photo": make_photo()})

    assert response.status_code == 302
    assert response.url == reverse("accounts:profile")
    member.user.refresh_from_db()
    assert member.user.photo
    assert AuditLog.objects.filter(action="accounts.photo_changed").exists()


@pytest.mark.django_db
def test_upload_says_so_on_the_page(client, school_a, login_as, make_photo):
    login_as(school_a)

    response = client.post(
        reverse("accounts:photo"), {"photo": make_photo()}, follow=True
    )

    assert b"Your photo was updated." in response.content


@pytest.mark.django_db
def test_no_file_chosen_gets_a_clear_message(client, school_a, login_as):
    member = login_as(school_a)

    response = client.post(reverse("accounts:photo"), {}, follow=True)

    assert b"Choose a photo first." in response.content
    member.user.refresh_from_db()
    assert not member.user.photo


@pytest.mark.django_db
def test_a_file_that_is_not_a_picture_gets_a_clear_message(client, school_a, login_as):
    from django.core.files.uploadedfile import SimpleUploadedFile

    member = login_as(school_a)
    fake = SimpleUploadedFile("face.jpg", b"not a photo", content_type="image/jpeg")

    response = client.post(reverse("accounts:photo"), {"photo": fake}, follow=True)

    assert b"not a photo we can read" in response.content
    member.user.refresh_from_db()
    assert not member.user.photo


@pytest.mark.django_db
def test_the_upload_url_rejects_get_requests(client, school_a, login_as):
    login_as(school_a)

    assert client.get(reverse("accounts:photo")).status_code == 405


@pytest.mark.django_db
def test_an_upload_never_touches_another_member(
    client, school_a, login_as, make_member, make_photo
):
    """The URL carries no user id, so there is nothing to swap for someone else's."""
    login_as(school_a)
    other = make_member(school_a, Role.TEACHER)

    client.post(reverse("accounts:photo"), {"photo": make_photo()})

    other.user.refresh_from_db()
    assert not other.user.photo
