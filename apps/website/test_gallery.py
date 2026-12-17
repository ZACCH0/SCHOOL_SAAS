"""The school photo gallery: manager uploads/visibility, public pages, and
the tenant rules around both."""

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image

from apps.audit.models import AuditLog
from apps.schools.models import Membership
from apps.website.models import GalleryPhoto
from apps.website.services import add_gallery_photos, update_gallery_photo

Role = Membership.Role
ADDED = "website.gallery_photos_added"
UPDATED = "website.gallery_photo_updated"


def make_gallery_photo(school, *, caption="", is_published=True, name="photo.jpg"):
    from io import BytesIO

    from django.core.files.base import ContentFile

    buffer = BytesIO()
    Image.new("RGB", (800, 600), (15, 118, 110)).save(buffer, format="JPEG")
    photo = GalleryPhoto(
        school=school, caption=caption, is_published=is_published
    )
    photo.image.save(name, ContentFile(buffer.getvalue()), save=False)
    photo.save()
    return photo


@pytest.fixture
def site(school_a):
    school_a.name = "Alpha Model School"
    school_a.save()
    return school_a


def fake_image(name="fake.jpg"):
    return SimpleUploadedFile(name, b"not a picture", content_type="image/jpeg")


def big_file(name="big.jpg"):
    return SimpleUploadedFile(
        name, b"x" * (2 * 1024 * 1024 + 1), content_type="image/jpeg"
    )


# ----- The model and public pages -----


@pytest.mark.django_db
def test_gallery_photos_are_school_scoped(site, school_b):
    alpha_photo = make_gallery_photo(site, caption="Alpha assembly")
    beta_photo = make_gallery_photo(school_b, caption="Beta assembly")

    assert list(GalleryPhoto.objects.for_school(site)) == [alpha_photo]
    assert list(GalleryPhoto.objects.for_school(school_b)) == [beta_photo]


@pytest.mark.django_db
def test_without_published_photos_the_gallery_section_and_link_are_hidden(
    client, site
):
    content = client.get(reverse("public:home", args=["alpha"])).content.decode()

    assert 'id="gallery"' not in content
    assert "Life at school" not in content
    assert reverse("public:gallery", args=["alpha"]) not in content
    assert "Gallery" not in content


@pytest.mark.django_db
def test_home_shows_published_photos_with_captions_and_a_full_gallery_link(
    client, site, school_b
):
    shown = make_gallery_photo(site, caption="Sports day")
    hidden = make_gallery_photo(site, caption="Draft picture", is_published=False)
    other = make_gallery_photo(school_b, caption="Other school picture")

    content = client.get(reverse("public:home", args=["alpha"])).content.decode()

    assert 'id="gallery"' in content
    assert "Life at school" in content
    assert shown.image.url in content
    assert "Sports day" in content
    assert reverse("public:gallery", args=["alpha"]) in content
    assert "View full gallery" in content
    assert "Photos shown only with the permission of parents and guardians." in content
    assert hidden.image.url not in content
    assert "Draft picture" not in content
    assert other.image.url not in content
    assert "Other school picture" not in content


@pytest.mark.django_db
def test_home_preview_stops_at_six_but_full_gallery_lists_every_published_photo(
    client, site
):
    photos = [
        make_gallery_photo(site, caption=f"Photo {index}", name=f"p{index}.jpg")
        for index in range(8)
    ]
    hidden = make_gallery_photo(site, caption="Hidden one", is_published=False)

    home = client.get(reverse("public:home", args=["alpha"]))
    assert len(home.context["gallery"]) == 6
    home_content = home.content.decode()
    assert sum(photo.image.url in home_content for photo in photos) == 6
    assert hidden.image.url not in home_content

    gallery = client.get(reverse("public:gallery", args=["alpha"]))
    assert gallery.status_code == 200
    assert len(gallery.context["photos"]) == 8
    assert set(gallery.context["photos"]) == set(photos)
    gallery_content = gallery.content.decode()
    for photo in photos:
        assert photo.image.url in gallery_content
        assert photo.caption in gallery_content
    assert hidden.image.url not in gallery_content
    assert "Hidden one" not in gallery_content
    assert "Life at school" in gallery_content
    assert reverse("public:home", args=["alpha"]) in gallery_content


@pytest.mark.django_db
def test_captions_are_escaped_on_both_public_pages(client, site):
    make_gallery_photo(site, caption="<script>alert(1)</script>")

    for name in ("public:home", "public:gallery"):
        content = client.get(reverse(name, args=["alpha"])).content.decode()
        assert "<script>alert(1)</script>" not in content
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in content


@pytest.mark.django_db
def test_gallery_tiles_are_uniform_and_open_the_photo_viewer(client, site):
    one = make_gallery_photo(site, caption="Sports day", name="one.jpg")
    two = make_gallery_photo(site, caption="Assembly", name="two.jpg")

    content = client.get(reverse("public:gallery", args=["alpha"])).content.decode()

    # Every tile is the same 4:3 frame, cropped to fill (object-cover), and
    # carries the full image + caption for the viewer.
    assert content.count(" data-gallery-photo data-full=") == 2
    assert content.count("aspect-[4/3]") == 2
    assert content.count("object-cover") == 2
    for photo in (one, two):
        assert f'id="photo-{photo.pk}"' in content
        assert f'href="{photo.image.url}"' in content
        assert f'src="{photo.image.url}"' in content
        assert f'data-caption="{photo.caption}"' in content
    # A single dialog viewer with close / previous / next and a counter.
    assert content.count('<dialog id="photo-viewer"') == 1
    for element in ("viewer-image", "viewer-caption", "viewer-counter", "viewer-close", "viewer-prev", "viewer-next"):
        assert f'id="{element}"' in content
    assert "Select a photo to view it larger." in content
    assert "2 photos from Alpha Model School." in content


@pytest.mark.django_db
def test_home_gallery_tiles_link_to_their_photo_in_the_gallery(client, site):
    photo = make_gallery_photo(site, caption="Sports day")

    content = client.get(reverse("public:home", args=["alpha"])).content.decode()

    assert f'href="{reverse("public:gallery", args=["alpha"])}#photo-{photo.pk}"' in content
    assert "aspect-[4/3]" in content
    assert "object-cover" in content
    assert 'loading="lazy"' in content
    assert content.count("aspect-[4/3]") == 1
    # The home preview has no viewer script; it sends visitors to the gallery.
    assert 'id="photo-viewer"' not in content
    assert content.count("data-gallery-photo") == 0


@pytest.mark.django_db
def test_empty_gallery_page_has_no_photo_viewer(client, site):
    content = client.get(reverse("public:gallery", args=["alpha"])).content.decode()

    assert "No photos yet" in content
    assert 'id="photo-viewer"' not in content
    assert "data-gallery-photo" not in content


@pytest.mark.django_db
def test_caption_quotes_stay_inside_the_data_attribute(client, site):
    make_gallery_photo(site, caption='Say "cheese" & smile')

    content = client.get(reverse("public:gallery", args=["alpha"])).content.decode()

    assert 'data-caption="Say &quot;cheese&quot; &amp; smile"' in content
    assert 'data-caption="Say "cheese"' not in content


@pytest.mark.django_db
def test_full_gallery_page_without_photos_says_so(client, site):
    response = client.get(reverse("public:gallery", args=["alpha"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert "No photos yet" in content
    assert "Alpha Model School" in content


@pytest.mark.django_db
def test_unknown_and_inactive_school_gallery_pages_are_404(client, site):
    assert client.get(reverse("public:gallery", args=["missing"])).status_code == 404
    site.is_active = False
    site.save(update_fields=["is_active"])
    assert client.get(reverse("public:gallery", args=["alpha"])).status_code == 404


@pytest.mark.django_db
def test_public_gallery_rejects_post(client, site):
    assert client.post(reverse("public:gallery", args=["alpha"])).status_code == 405


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_a_localhost_subdomain_serves_the_public_gallery(client, site):
    make_gallery_photo(site, caption="From the subdomain")

    response = client.get("/gallery/", HTTP_HOST="alpha.localhost")

    assert response.status_code == 200
    assert "From the subdomain" in response.content.decode()
    assert "Log out" not in response.content.decode()


# ----- Who may open the manager -----


@pytest.mark.django_db
def test_anonymous_visitor_is_sent_to_login(client, site):
    response = client.get(reverse("website:gallery"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.TEACHER, Role.BURSAR, Role.PARENT, Role.STUDENT])
def test_other_roles_cannot_open_the_gallery_manager(
    client, site, login_as, role, make_photo
):
    login_as(site, role)

    assert client.get(reverse("website:gallery")).status_code == 403
    response = client.post(
        reverse("website:gallery"), {"photos": [make_photo(name="x.jpg")]}
    )
    assert response.status_code == 403
    assert not GalleryPhoto.objects.exists()
    assert not AuditLog.objects.filter(action=ADDED).exists()


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.OWNER, Role.ADMIN])
def test_owner_and_admin_open_the_gallery_manager(client, site, login_as, role):
    login_as(site, role)

    response = client.get(reverse("website:gallery"))

    assert response.status_code == 200
    content = response.content.decode()
    assert "Website gallery" in content
    assert "No gallery photos yet" in content
    assert "Only publish photos of children when their parents have given permission." in content
    assert reverse("website:settings") in content


@pytest.mark.django_db
def test_gallery_upload_controls_open_the_picker_and_auto_submit(
    client, site, login_as
):
    login_as(site, Role.OWNER)

    content = client.get(reverse("website:gallery")).content.decode()

    # Clicking the drop zone label or the header "Upload photos" link opens
    # the hidden multi-file input, and data-photo-input submits on change.
    assert 'for="id_photos"' in content
    assert 'id="id_photos"' in content
    assert 'name="photos"' in content
    assert "multiple" in content
    assert "data-photo-input" in content
    assert 'href="#upload"' in content
    assert 'action_url' not in content


@pytest.mark.django_db
def test_managers_see_uploaded_photos_with_status_and_edit_link(
    client, site, login_as
):
    shown = make_gallery_photo(site, caption="On the site")
    hidden = make_gallery_photo(site, caption="Not on the site", is_published=False)
    login_as(site, Role.OWNER)

    content = client.get(reverse("website:gallery")).content.decode()

    assert shown.image.url in content
    assert hidden.image.url in content
    assert "On website" in content
    assert "Hidden" in content
    assert reverse("website:gallery_edit", args=[shown.pk]) in content
    assert reverse("website:gallery_edit", args=[hidden.pk]) in content


# ----- Uploading -----


@pytest.mark.django_db
def test_owner_uploads_a_photo_it_is_resized_published_and_audited(
    client, site, login_as, make_photo
):
    membership = login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:gallery"),
        {"photos": [make_photo(size=(2000, 1000), name="assembly.jpg")]},
        follow=True,
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "Photo added." in content
    photo = GalleryPhoto.objects.for_school(site).get()
    assert photo.is_published is True
    assert photo.caption == ""
    assert photo.image.name.startswith("photos/website/gallery/")
    assert photo.image.name.endswith(".jpg")
    with Image.open(photo.image.path) as image:
        assert image.format == "JPEG"
        assert image.size == (1200, 900)
    entry = AuditLog.objects.get(action=ADDED)
    assert entry.school == site
    assert entry.actor == membership.user
    assert entry.metadata == {"count": 1, "photo_ids": [photo.pk]}


@pytest.mark.django_db
def test_portrait_and_landscape_uploads_both_become_the_same_4x3_frame(
    client, site, login_as, make_photo
):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:gallery"),
        {
            "photos": [
                make_photo(size=(600, 1200), name="portrait.jpg"),
                make_photo(size=(1600, 900), name="landscape.jpg"),
            ]
        },
        follow=True,
    )

    assert response.status_code == 200
    assert "2 photos added." in response.content.decode()
    photos = list(GalleryPhoto.objects.for_school(site))
    assert len(photos) == 2
    for photo in photos:
        with Image.open(photo.image.path) as image:
            assert image.format == "JPEG"
            assert image.size == (1200, 900)


def make_old_gallery_photo(school, size=(736, 1104), *, caption="Old photo"):
    """A row stored the way uploads worked before the 4:3 frame."""
    from io import BytesIO

    from django.core.files.base import ContentFile

    buffer = BytesIO()
    Image.new("RGB", size, (200, 60, 60)).save(buffer, format="JPEG")
    photo = GalleryPhoto(school=school, caption=caption, is_published=True)
    photo.image.save("old.jpg", ContentFile(buffer.getvalue()), save=False)
    photo.save()
    return photo


def make_barred_gallery_photo(school, *, caption="Blurred border photo"):
    """A row stored the old blurred-border way: sharp 600 x 900 picture
    centred on a grey 1200 x 900 frame."""
    from io import BytesIO

    from django.core.files.base import ContentFile

    frame = Image.new("RGB", (1200, 900), (153, 153, 153))
    frame.paste(Image.new("RGB", (600, 900), (15, 118, 110)), (300, 0))
    buffer = BytesIO()
    frame.save(buffer, format="JPEG", quality=95)
    photo = GalleryPhoto(school=school, caption=caption, is_published=True)
    photo.image.save("bordered.jpg", ContentFile(buffer.getvalue()), save=False)
    photo.save()
    return photo


@pytest.mark.django_db
def test_remake_gallery_photos_command_crops_old_pictures_and_is_safe_to_rerun(
    site,
):
    from io import StringIO

    from django.core.files.storage import default_storage
    from django.core.management import call_command

    old = make_old_gallery_photo(site, size=(736, 1104))
    barred = make_barred_gallery_photo(site)
    old_name = old.image.name
    barred_name = barred.image.name

    dry = StringIO()
    call_command("remake_gallery_photos", "--dry-run", stdout=dry)
    old.refresh_from_db()
    barred.refresh_from_db()
    assert "Would crop 2 gallery photo(s)" in dry.getvalue()
    assert old.image.name == old_name
    assert barred.image.name == barred_name

    out = StringIO()
    call_command("remake_gallery_photos", stdout=out)
    old.refresh_from_db()
    barred.refresh_from_db()
    assert "Cropped 2 gallery photo(s)" in out.getvalue()
    assert old.image.name != old_name
    assert barred.image.name != barred_name
    assert not default_storage.exists(old_name)
    assert not default_storage.exists(barred_name)
    for photo, expected in ((old, (200, 60, 60)), (barred, (15, 118, 110))):
        with Image.open(photo.image.path) as image:
            assert image.format == "JPEG"
            assert image.size == (1200, 900)
            rgb = image.convert("RGB")
            # Solid picture edge to edge: no grey bars in any corner.
            for point in ((5, 5), (1195, 5), (5, 895), (1195, 895)):
                pixel = rgb.getpixel(point)
                assert all(abs(a - b) < 15 for a, b in zip(pixel, expected))

    # Second run: both pictures already fill 1200 x 900, nothing is re-encoded.
    again = StringIO()
    call_command("remake_gallery_photos", stdout=again)
    old.refresh_from_db()
    barred.refresh_from_db()
    assert "Cropped 0 gallery photo(s); 2 already fill 1200 x 900." in again.getvalue()
    assert old.image.name != old_name
    assert barred.image.name != barred_name


@pytest.mark.django_db
def test_admin_can_upload_several_photos_at_once(client, site, login_as, make_photo):
    login_as(site, Role.ADMIN)

    response = client.post(
        reverse("website:gallery"),
        {
            "photos": [
                make_photo(name="one.jpg"),
                make_photo(fmt="PNG", name="two.png", content_type="image/png"),
            ]
        },
        follow=True,
    )

    assert response.status_code == 200
    assert "2 photos added." in response.content.decode()
    photos = list(GalleryPhoto.objects.for_school(site))
    assert len(photos) == 2
    assert len({photo.image.name for photo in photos}) == 2
    with Image.open(photos[1].image.path) as image:
        assert image.format == "JPEG"
    entry = AuditLog.objects.get(action=ADDED)
    assert entry.metadata["count"] == 2
    assert sorted(entry.metadata["photo_ids"]) == sorted(p.pk for p in photos)


@pytest.mark.django_db
def test_uploading_without_a_file_shows_a_message_and_creates_nothing(
    client, site, login_as
):
    login_as(site, Role.OWNER)

    response = client.post(reverse("website:gallery"))

    assert response.status_code == 200
    assert "Choose at least one photo first." in response.content.decode()
    assert not GalleryPhoto.objects.exists()
    assert not AuditLog.objects.filter(action=ADDED).exists()


@pytest.mark.django_db
def test_a_text_file_named_jpg_is_refused(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:gallery"), {"photos": [fake_image("fake.jpg")]}
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "That file is not a photo we can read." in content
    assert not GalleryPhoto.objects.exists()
    assert not AuditLog.objects.filter(action=ADDED).exists()


@pytest.mark.django_db
def test_a_file_over_two_mb_is_refused(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:gallery"), {"photos": [big_file("big.jpg")]}
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "That photo is larger than 2 MB. Choose a smaller one." in content
    assert not GalleryPhoto.objects.exists()
    assert not AuditLog.objects.filter(action=ADDED).exists()


@pytest.mark.django_db
def test_one_bad_file_in_a_batch_stores_nothing(client, site, login_as, make_photo):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:gallery"),
        {"photos": [make_photo(name="good.jpg"), fake_image("bad.jpg")]},
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "bad.jpg: That file is not a photo we can read." in content
    assert not GalleryPhoto.objects.exists()
    assert not AuditLog.objects.filter(action=ADDED).exists()


@pytest.mark.django_db
def test_uploads_never_touch_another_school(client, site, school_b, login_as, make_photo):
    login_as(school_b, Role.OWNER)

    response = client.post(
        reverse("website:gallery"), {"photos": [make_photo(name="beta.jpg")]},
        follow=True,
    )

    assert response.status_code == 200
    assert not GalleryPhoto.objects.for_school(site).exists()
    photo = GalleryPhoto.objects.for_school(school_b).get()
    assert AuditLog.objects.get(action=ADDED).school == school_b
    assert photo.school == school_b


# ----- Editing caption and visibility -----


@pytest.mark.django_db
def test_owner_edits_caption_and_hides_a_photo_then_it_leaves_the_public_pages(
    client, site, login_as
):
    photo = make_gallery_photo(site, caption="Old caption")
    membership = login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:gallery_edit", args=[photo.pk]),
        {"caption": "Sports day 2026", "is_published": ""},
        follow=True,
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "Photo updated." in content
    photo.refresh_from_db()
    assert photo.caption == "Sports day 2026"
    assert photo.is_published is False
    entry = AuditLog.objects.get(action=UPDATED)
    assert entry.school == site
    assert entry.actor == membership.user
    assert entry.metadata == {"fields": ["caption", "is_published"]}

    home = client.get(reverse("public:home", args=["alpha"])).content.decode()
    gallery = client.get(reverse("public:gallery", args=["alpha"])).content.decode()
    assert photo.image.url not in home
    assert "Sports day 2026" not in home
    assert photo.image.url not in gallery


@pytest.mark.django_db
def test_admin_can_publish_a_hidden_photo_again(client, site, login_as):
    photo = make_gallery_photo(site, caption="Hidden", is_published=False)
    login_as(site, Role.ADMIN)

    response = client.post(
        reverse("website:gallery_edit", args=[photo.pk]),
        {"caption": "Hidden", "is_published": "on"},
        follow=True,
    )

    assert response.status_code == 200
    assert "Photo updated." in response.content.decode()
    photo.refresh_from_db()
    assert photo.is_published is True
    content = client.get(reverse("public:gallery", args=["alpha"])).content.decode()
    assert photo.image.url in content


@pytest.mark.django_db
def test_unchanged_edit_says_nothing_changed_and_writes_no_audit(
    client, site, login_as
):
    photo = make_gallery_photo(site, caption="Same")
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:gallery_edit", args=[photo.pk]),
        {"caption": "  Same  ", "is_published": "on"},
        follow=True,
    )

    assert response.status_code == 200
    assert "Nothing changed." in response.content.decode()
    assert not AuditLog.objects.filter(action=UPDATED).exists()


@pytest.mark.django_db
def test_edit_page_is_prefilled_and_links_back(client, site, login_as):
    photo = make_gallery_photo(site, caption="My caption")
    login_as(site, Role.OWNER)

    response = client.get(reverse("website:gallery_edit", args=[photo.pk]))
    content = response.content.decode()

    assert response.status_code == 200
    assert "My caption" in content
    assert photo.image.url in content
    assert reverse("website:gallery") in content


@pytest.mark.django_db
def test_another_schools_photo_cannot_be_edited_by_id(client, site, school_b, login_as):
    other = make_gallery_photo(school_b, caption="Beta photo")
    login_as(site, Role.OWNER)

    page = client.get(reverse("website:gallery_edit", args=[other.pk]))
    response = client.post(
        reverse("website:gallery_edit", args=[other.pk]),
        {"caption": "Hacked", "is_published": ""},
    )

    assert page.status_code == 404
    assert response.status_code == 404
    other.refresh_from_db()
    assert other.caption == "Beta photo"
    assert other.is_published is True
    assert not AuditLog.objects.filter(action=UPDATED).exists()


@pytest.mark.django_db
def test_a_non_numeric_photo_id_is_404(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.get("/website/gallery/not-a-number/edit/")

    assert response.status_code == 404


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.TEACHER, Role.BURSAR, Role.PARENT, Role.STUDENT])
def test_other_roles_cannot_edit_a_photo(client, site, login_as, role):
    photo = make_gallery_photo(site, caption="Original")
    login_as(site, role)

    assert client.get(reverse("website:gallery_edit", args=[photo.pk])).status_code == 403
    response = client.post(
        reverse("website:gallery_edit", args=[photo.pk]),
        {"caption": "Hacked", "is_published": ""},
    )
    assert response.status_code == 403
    photo.refresh_from_db()
    assert photo.caption == "Original"
    assert photo.is_published is True


@pytest.mark.django_db
def test_anonymous_visitor_is_sent_to_login_on_edit(client, site):
    photo = make_gallery_photo(site)

    response = client.get(reverse("website:gallery_edit", args=[photo.pk]))

    assert response.status_code == 302
    assert "/accounts/login/" in response.url


# ----- The services enforce the same rules -----


@pytest.mark.django_db
def test_a_teacher_cannot_call_the_gallery_services_directly(
    make_request, site, make_photo
):
    request = make_request(site, role=Role.TEACHER)
    photo = make_gallery_photo(site, caption="Original")

    with pytest.raises(PermissionDenied):
        add_gallery_photos(request, [make_photo(name="x.jpg")])
    with pytest.raises(PermissionDenied):
        update_gallery_photo(request, photo, caption="Hacked", is_published=False)

    assert GalleryPhoto.objects.for_school(site).count() == 1
    assert not AuditLog.objects.filter(action__startswith="website.gallery").exists()


@pytest.mark.django_db
def test_the_update_service_refuses_another_schools_photo(make_request, site, school_b):
    request = make_request(site, role=Role.OWNER)
    other = make_gallery_photo(school_b, caption="Beta")

    with pytest.raises(PermissionDenied):
        update_gallery_photo(request, other, caption="Hacked", is_published=False)

    other.refresh_from_db()
    assert other.caption == "Beta"
    assert not AuditLog.objects.filter(action=UPDATED).exists()


@pytest.mark.django_db
def test_the_add_service_needs_at_least_one_upload(make_request, site):
    request = make_request(site, role=Role.OWNER)

    with pytest.raises(ValidationError):
        add_gallery_photos(request, [])

    assert not GalleryPhoto.objects.exists()


@pytest.mark.django_db
def test_the_add_service_uses_request_school_not_any_input(
    make_request, site, school_b, make_photo
):
    request = make_request(site, role=Role.OWNER)

    created = add_gallery_photos(request, [make_photo(name="class.jpg")])

    assert len(created) == 1
    assert created[0].school == site
    assert not GalleryPhoto.objects.for_school(school_b).exists()
    assert AuditLog.objects.get(action=ADDED).school == site
