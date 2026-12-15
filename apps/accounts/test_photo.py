"""Own-photo rule: a member replaces their own picture, nobody else's.

The size cap and the "is it really a picture" check are enforced on the server,
because the extension and the browser's declared type are both guesses.
"""

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory
from PIL import Image

from apps.audit.models import AuditLog
from apps.schools.models import Membership

from .services import set_own_photo

Role = Membership.Role


@pytest.mark.django_db
def test_member_replaces_own_photo_and_it_is_resized(school_a, make_request, make_photo):
    request = make_request(school_a, Role.TEACHER)

    set_own_photo(request, make_photo(size=(1600, 1200)))

    request.user.refresh_from_db()
    assert request.user.photo.name.startswith("photos/users/")
    assert request.user.photo.name.endswith(".jpg")
    with Image.open(request.user.photo.path) as saved:
        assert max(saved.size) <= 512
    assert AuditLog.objects.filter(action="accounts.photo_changed").exists()


@pytest.mark.django_db
def test_replacing_a_photo_uses_a_new_file_name(school_a, make_request, make_photo):
    """A new key per upload, otherwise browsers keep showing the old face."""
    request = make_request(school_a, Role.TEACHER)

    set_own_photo(request, make_photo())
    request.user.refresh_from_db()
    first = request.user.photo.name

    set_own_photo(request, make_photo())
    request.user.refresh_from_db()

    assert request.user.photo.name != first


@pytest.mark.django_db
def test_a_photo_over_two_megabytes_is_refused(school_a, make_request):
    request = make_request(school_a, Role.TEACHER)
    oversized = SimpleUploadedFile(
        "huge.jpg", b"0" * (2 * 1024 * 1024 + 1), content_type="image/jpeg"
    )

    with pytest.raises(ValidationError):
        set_own_photo(request, oversized)

    request.user.refresh_from_db()
    assert not request.user.photo


@pytest.mark.django_db
def test_a_file_that_is_not_a_picture_is_refused(school_a, make_request):
    request = make_request(school_a, Role.TEACHER)
    not_a_picture = SimpleUploadedFile(
        "notes.jpg", b"this is text pretending to be a photo", content_type="image/jpeg"
    )

    with pytest.raises(ValidationError):
        set_own_photo(request, not_a_picture)

    request.user.refresh_from_db()
    assert not request.user.photo


@pytest.mark.django_db
def test_a_png_is_stored_as_jpeg(school_a, make_request, make_photo):
    request = make_request(school_a, Role.TEACHER)

    set_own_photo(request, make_photo(fmt="PNG", name="face.png", content_type="image/png"))

    request.user.refresh_from_db()
    assert request.user.photo.name.endswith(".jpg")


@pytest.mark.django_db
def test_uploading_changes_only_the_actor(school_a, make_request, make_member, make_photo):
    """There is no id parameter, so another person's picture cannot be touched."""
    request = make_request(school_a, Role.TEACHER)
    someone_else = make_member(school_a, Role.TEACHER)

    set_own_photo(request, make_photo())

    someone_else.user.refresh_from_db()
    assert not someone_else.user.photo


@pytest.mark.django_db
def test_a_user_without_a_school_cannot_set_a_photo(make_photo):
    user = get_user_model().objects.create_user("lonely", password="S3cure-pass!")
    request = RequestFactory().get("/")
    request.user = user
    request.membership = None
    request.school = None

    with pytest.raises(PermissionDenied):
        set_own_photo(request, make_photo())
