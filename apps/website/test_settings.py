"""The school website settings page: who may edit it, what is saved, and
the photo rules. The school always comes from request.school, never input."""

from datetime import date

import pytest
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from apps.audit.models import AuditLog
from apps.schools.models import Membership
from apps.website.services import update_website_settings

Role = Membership.Role
ACTION = "website.settings_updated"


@pytest.fixture
def site(school_a):
    school_a.name = "Alpha Model School"
    school_a.headline = "Learning with character"
    school_a.tagline = "A primary school in Saki."
    school_a.about = "We have taught children here since 1998."
    school_a.motto = "Knowledge and Character"
    school_a.founded_year = 1998
    school_a.address = "12 Market Road, Saki"
    school_a.phone = "08030000000"
    school_a.email = "hello@alpha.example"
    school_a.save()
    return school_a


def payload(school, **overrides):
    """A complete settings form post, as a browser sends every field."""
    data = {
        "headline": school.headline,
        "tagline": school.tagline,
        "about": school.about,
        "admissions_text": school.admissions_text,
        "motto": school.motto,
        "founded_year": "" if school.founded_year is None else school.founded_year,
        "address": school.address,
        "phone": school.phone,
        "email": school.email,
    }
    data.update(overrides)
    return data


def big_text_file(name="big.jpg"):
    return SimpleUploadedFile(
        name, b"x" * (2 * 1024 * 1024 + 1), content_type="image/jpeg"
    )


def fake_image(name="fake.jpg"):
    return SimpleUploadedFile(name, b"this is not a picture", content_type="image/jpeg")


def website_audits():
    return AuditLog.objects.filter(action=ACTION)


# ----- Who may open the page -----


@pytest.mark.django_db
def test_anonymous_visitor_is_sent_to_login(client, site):
    response = client.get(reverse("website:settings"))

    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.TEACHER, Role.BURSAR, Role.PARENT, Role.STUDENT])
def test_other_roles_cannot_open_or_post_the_page(client, site, login_as, role):
    login_as(site, role)

    assert client.get(reverse("website:settings")).status_code == 403
    response = client.post(
        reverse("website:settings"), payload(site, headline="Hacked")
    )

    assert response.status_code == 403
    site.refresh_from_db()
    assert site.headline == "Learning with character"
    assert not website_audits().exists()


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.OWNER, Role.ADMIN])
def test_owner_and_admin_may_save(client, site, login_as, role):
    login_as(site, role)

    response = client.post(
        reverse("website:settings"),
        payload(site, headline=f"Saved by {role}"),
        follow=True,
    )

    assert response.status_code == 200
    assert "Website page updated." in response.content.decode()
    site.refresh_from_db()
    assert site.headline == f"Saved by {role}"
    entry = website_audits().get()
    assert entry.school == site
    assert entry.metadata == {"fields": ["headline"]}


@pytest.mark.django_db
def test_manager_navigation_link_shows_only_for_managers(client, site, login_as):
    login_as(site, Role.TEACHER)
    teacher_content = client.get(reverse("core:dashboard")).content.decode()
    assert 'href="/website/"' not in teacher_content

    login_as(site, Role.OWNER)
    owner_content = client.get(reverse("core:dashboard")).content.decode()
    assert 'href="/website/"' in owner_content


# ----- Reading and saving the settings -----


@pytest.mark.django_db
def test_page_prefills_current_values_and_links_to_the_public_page(
    client, site, login_as
):
    login_as(site, Role.OWNER)

    response = client.get(reverse("website:settings"))
    content = response.content.decode()

    assert response.status_code == 200
    assert response.context["public_url"] == "/schools/alpha/"
    assert 'href="/schools/alpha/"' in content
    assert "View public page" in content
    for text in (
        "Learning with character", "A primary school in Saki.",
        "We have taught children here since 1998.", "Knowledge and Character",
        "12 Market Road, Saki", "08030000000", "hello@alpha.example",
    ):
        assert text in content


@pytest.mark.django_db
def test_saving_text_updates_the_school_and_writes_one_audit_entry(
    client, site, login_as
):
    member = login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        {
            "headline": "  Building future leaders  ",
            "tagline": "A school in Saki.",
            "about": "Line one.\nLine two.",
            "motto": "Duty and Honour",
            "founded_year": "2001",
            "address": "3 New Road, Saki",
            "phone": "08031234567",
            "email": "office@alpha.example",
        },
        follow=True,
    )

    assert response.status_code == 200
    assert "Website page updated." in response.content.decode()
    site.refresh_from_db()
    assert site.headline == "Building future leaders"
    assert site.tagline == "A school in Saki."
    assert site.about == "Line one.\nLine two."
    assert site.motto == "Duty and Honour"
    assert site.founded_year == 2001
    assert site.address == "3 New Road, Saki"
    assert site.phone == "08031234567"
    assert site.email == "office@alpha.example"
    entry = website_audits().get()
    assert entry.actor == member.user
    assert entry.school == site
    assert entry.target_id == str(site.pk)
    assert entry.metadata == {
        "fields": [
            "headline", "tagline", "about", "founded_year",
            "motto", "address", "phone", "email",
        ]
    }


@pytest.mark.django_db
def test_admissions_text_is_saved_and_shown_on_the_public_admissions_page(
    client, site, login_as
):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        payload(
            site,
            admissions_text="  Visit the office with the birth certificate.  ",
        ),
        follow=True,
    )

    assert response.status_code == 200
    assert "Website page updated." in response.content.decode()
    site.refresh_from_db()
    assert site.admissions_text == "Visit the office with the birth certificate."
    assert website_audits().get().metadata == {"fields": ["admissions_text"]}

    public = client.get(reverse("public:admissions", args=["alpha"])).content.decode()
    assert "Visit the office with the birth certificate." in public


@pytest.mark.django_db
def test_settings_page_prefills_the_admissions_text(client, site, login_as):
    site.admissions_text = "Bring two passport photographs."
    site.save(update_fields=["admissions_text"])
    login_as(site, Role.OWNER)

    content = client.get(reverse("website:settings")).content.decode()

    assert 'name="admissions_text"' in content
    assert "Bring two passport photographs." in content


@pytest.mark.django_db
def test_saving_the_same_values_says_nothing_changed(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(reverse("website:settings"), payload(site), follow=True)

    assert response.status_code == 200
    assert "Nothing changed." in response.content.decode()
    assert not website_audits().exists()


@pytest.mark.django_db
def test_fields_may_be_cleared_and_the_page_goes_quiet(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        {
            "headline": "", "tagline": "", "about": "", "motto": "",
            "founded_year": "", "address": "", "phone": "", "email": "",
        },
        follow=True,
    )

    assert response.status_code == 200
    site.refresh_from_db()
    assert site.headline == "" and site.tagline == "" and site.about == ""
    assert site.motto == "" and site.founded_year is None
    assert site.address == "" and site.phone == "" and site.email == ""
    assert website_audits().get().metadata == {
        "fields": [
            "headline", "tagline", "about", "founded_year",
            "motto", "address", "phone", "email",
        ]
    }

    public = client.get(reverse("public:home", args=["alpha"])).content.decode()
    assert 'id="about"' not in public
    assert 'id="contact"' not in public
    assert "Learning with character" not in public
    assert "Alpha Model School" in public


# ----- Validation -----


@pytest.mark.django_db
def test_founded_year_cannot_be_in_the_future(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        payload(site, founded_year=date.today().year + 1, headline="Changed"),
        follow=True,
    )

    assert response.status_code == 200
    assert "The founding year cannot be in the future." in response.content.decode()
    site.refresh_from_db()
    assert site.headline == "Learning with character"
    assert site.founded_year == 1998
    assert not website_audits().exists()


@pytest.mark.django_db
def test_founded_year_has_an_oldest_sensible_value(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"), payload(site, founded_year=1799), follow=True
    )

    assert response.status_code == 200
    assert "greater than or equal to 1800" in response.content.decode()
    site.refresh_from_db()
    assert site.founded_year == 1998
    assert not website_audits().exists()


@pytest.mark.django_db
def test_current_and_earliest_year_are_accepted(client, site, login_as):
    login_as(site, Role.OWNER)

    this_year = client.post(
        reverse("website:settings"),
        payload(site, founded_year=date.today().year),
        follow=True,
    )
    site.refresh_from_db()
    assert this_year.status_code == 200
    assert site.founded_year == date.today().year

    earliest = client.post(
        reverse("website:settings"), payload(site, founded_year=1800), follow=True
    )
    site.refresh_from_db()
    assert earliest.status_code == 200
    assert site.founded_year == 1800


@pytest.mark.django_db
def test_non_numeric_founded_year_is_refused(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"), payload(site, founded_year="soon")
    )

    assert response.status_code == 200
    assert response.context["form"].errors["founded_year"]
    site.refresh_from_db()
    assert site.founded_year == 1998
    assert not website_audits().exists()


@pytest.mark.django_db
def test_invalid_email_is_refused(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        payload(site, email="not-an-email", headline="Changed"),
        follow=True,
    )

    assert response.status_code == 200
    assert "Enter a valid email address." in response.content.decode()
    site.refresh_from_db()
    assert site.email == "hello@alpha.example"
    assert site.headline == "Learning with character"
    assert not website_audits().exists()


@pytest.mark.django_db
def test_a_text_field_over_its_limit_is_refused(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"), payload(site, headline="x" * 201, motto="y" * 201)
    )

    assert response.status_code == 200
    errors = response.context["form"].errors
    assert "headline" in errors and "motto" in errors
    assert not website_audits().exists()


# ----- Photos -----


@pytest.mark.django_db
def test_hero_photo_is_shrunk_to_1600_and_saved_as_a_jpeg(
    client, site, login_as, make_photo
):
    login_as(site, Role.OWNER)
    upload = make_photo(fmt="JPEG", size=(2400, 1200), name="hero.jpg")

    response = client.post(
        reverse("website:settings"), payload(site, hero_photo=upload), follow=True
    )

    assert response.status_code == 200
    assert "Website page updated." in response.content.decode()
    site.refresh_from_db()
    assert site.hero_photo.name.startswith("photos/website/hero/")
    assert site.hero_photo.name.endswith(".jpg")
    with Image.open(site.hero_photo.path) as picture:
        assert picture.format == "JPEG"
        assert picture.size == (1600, 800)
    assert website_audits().get().metadata == {"fields": ["hero_photo"]}

    public = client.get(reverse("public:home", args=["alpha"])).content.decode()
    assert site.hero_photo.url in public


@pytest.mark.django_db
def test_replacing_a_photo_gets_a_fresh_file_name(
    client, site, login_as, make_photo
):
    login_as(site, Role.OWNER)
    client.post(
        reverse("website:settings"),
        payload(site, hero_photo=make_photo(size=(1000, 500), name="one.jpg")),
    )
    site.refresh_from_db()
    first_name = site.hero_photo.name

    client.post(
        reverse("website:settings"),
        payload(site, hero_photo=make_photo(size=(800, 400), name="two.jpg")),
    )
    site.refresh_from_db()

    assert site.hero_photo.name != first_name
    assert site.hero_photo.name.startswith("photos/website/hero/")
    assert website_audits().count() == 2


@pytest.mark.django_db
def test_png_about_photo_is_reencoded_to_a_bounded_jpeg(
    client, site, login_as, make_photo
):
    login_as(site, Role.OWNER)
    upload = make_photo(
        fmt="PNG", size=(2000, 1000), name="about.png", content_type="image/png"
    )

    response = client.post(
        reverse("website:settings"), payload(site, about_photo=upload), follow=True
    )

    assert response.status_code == 200
    site.refresh_from_db()
    assert site.about_photo.name.startswith("photos/website/about/")
    assert site.about_photo.name.endswith(".jpg")
    with Image.open(site.about_photo.path) as picture:
        assert picture.format == "JPEG"
        assert picture.size == (1600, 800)


@pytest.mark.django_db
def test_both_photos_can_be_saved_in_one_post(client, site, login_as, make_photo):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        payload(
            site,
            hero_photo=make_photo(size=(2000, 900), name="hero.jpg"),
            about_photo=make_photo(size=(1200, 800), name="about.jpg"),
        ),
        follow=True,
    )

    assert response.status_code == 200
    site.refresh_from_db()
    assert site.hero_photo and site.about_photo
    assert website_audits().get().metadata == {
        "fields": ["hero_photo", "about_photo"]
    }


@pytest.mark.django_db
def test_a_text_file_named_jpg_is_refused_as_hero_and_changes_nothing(
    client, site, login_as
):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        payload(site, hero_photo=fake_image(), headline="Should not save"),
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert (
        "Hero photo: That file is not a photo we can read. "
        "Use a JPEG, PNG or WebP picture." in content
    )
    site.refresh_from_db()
    assert not site.hero_photo
    assert site.headline == "Learning with character"
    assert not website_audits().exists()


@pytest.mark.django_db
def test_an_oversized_hero_photo_is_refused_before_the_service(
    client, site, login_as
):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        payload(site, hero_photo=big_text_file(), headline="Should not save"),
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "That photo is larger than 2 MB. Choose a smaller one." in content
    site.refresh_from_db()
    assert not site.hero_photo
    assert site.headline == "Learning with character"
    assert not website_audits().exists()


@pytest.mark.django_db
def test_a_bad_about_photo_stops_a_valid_hero_photo_being_stored(
    client, site, login_as, make_photo
):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:settings"),
        payload(
            site,
            hero_photo=make_photo(size=(2000, 900), name="good.jpg"),
            about_photo=fake_image("about.jpg"),
            headline="Should not save",
        ),
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "About photo: That file is not a photo we can read." in content
    site.refresh_from_db()
    assert not site.hero_photo
    assert site.headline == "Learning with character"
    assert not website_audits().exists()


@pytest.mark.django_db
def test_a_failed_replace_leaves_the_existing_photo_in_place(
    client, site, login_as, make_photo
):
    login_as(site, Role.OWNER)
    client.post(
        reverse("website:settings"),
        payload(site, hero_photo=make_photo(size=(1000, 500), name="first.jpg")),
    )
    site.refresh_from_db()
    original_name = site.hero_photo.name

    response = client.post(
        reverse("website:settings"),
        payload(
            site,
            hero_photo=make_photo(size=(800, 400), name="second.jpg"),
            about_photo=big_text_file("about.jpg"),
        ),
        follow=True,
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "That photo is larger than 2 MB. Choose a smaller one." in content
    site.refresh_from_db()
    assert site.hero_photo.name == original_name


# ----- Tenant isolation and the service -----


@pytest.mark.django_db
def test_editing_one_school_never_touches_another_school(
    client, site, school_b, login_as
):
    school_b.headline = "Beta headline"
    school_b.save()
    membership = login_as(school_b, Role.ADMIN)

    page = client.get(reverse("website:settings")).content.decode()
    assert "Beta headline" in page
    assert "Alpha Model School" not in page

    response = client.post(
        reverse("website:settings"),
        payload(school_b, headline="Beta updated", phone="07000000000"),
        follow=True,
    )

    assert response.status_code == 200
    site.refresh_from_db()
    school_b.refresh_from_db()
    assert site.headline == "Learning with character"
    assert site.phone == "08030000000"
    assert school_b.headline == "Beta updated"
    assert school_b.phone == "07000000000"
    entry = website_audits().get()
    assert entry.school == school_b
    assert entry.actor == membership.user


@pytest.mark.django_db
def test_a_teacher_cannot_call_the_service_directly(make_request, site):
    request = make_request(site, role=Role.TEACHER)

    with pytest.raises(PermissionDenied):
        update_website_settings(request, fields={"headline": "Changed"})

    site.refresh_from_db()
    assert site.headline == "Learning with character"
    assert not website_audits().exists()


@pytest.mark.django_db
def test_the_service_updates_only_request_school_and_returns_changed_fields(
    make_request, site, school_b
):
    request = make_request(site, role=Role.OWNER)

    changes = update_website_settings(
        request,
        fields={"headline": "New headline", "tagline": "New tagline"},
    )

    assert changes == ["headline", "tagline"]
    site.refresh_from_db()
    school_b.refresh_from_db()
    assert site.headline == "New headline"
    assert site.tagline == "New tagline"
    assert school_b.headline == ""
    assert school_b.tagline == ""
    entry = website_audits().get()
    assert entry.school == site
    assert entry.metadata == {"fields": ["headline", "tagline"]}
