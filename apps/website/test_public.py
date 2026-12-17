"""The public school home page: real data only, and how its address resolves."""

from datetime import date

import pytest
from django.test import override_settings
from django.urls import reverse

from apps.classes.models import Level, SchoolClass
from apps.schools.models import Membership
from apps.students.models import Student

Role = Membership.Role


def _student(school, first, status=Student.Status.ACTIVE):
    return Student.objects.create(
        school=school, first_name=first, last_name="Pupil", sex="male",
        date_of_birth=date(2018, 1, 1),
        admission_number=f"ADM-{first}", status=status,
    )


@pytest.fixture
def alpha(school_a):
    school_a.name = "Alpha Model School"
    school_a.headline = "Learning with character"
    school_a.tagline = "A primary school in Saki, Oyo State."
    school_a.about = "We have taught children in Saki since 1998."
    school_a.motto = "Knowledge and Character"
    school_a.founded_year = 1998
    school_a.address = "12 Market Road, Saki"
    school_a.phone = "08030000000"
    school_a.email = "hello@alpha.example"
    school_a.save()
    return school_a


@pytest.fixture
def alpha_setup(alpha, make_session, make_member):
    make_session(alpha, name="2026/2027", current=True)
    level = Level.objects.create(school=alpha, name="Primary", order=1)
    SchoolClass.objects.create(school=alpha, level=level, name="Primary 1", order=1)
    SchoolClass.objects.create(school=alpha, level=level, name="Primary 6", order=6)
    _student(alpha, "Ade")
    _student(alpha, "Bola")
    _student(alpha, "Chidi", status=Student.Status.GRADUATED)
    make_member(alpha, Role.TEACHER)
    inactive = make_member(alpha, Role.TEACHER)
    inactive.is_active = False
    inactive.save(update_fields=["is_active"])
    make_member(alpha, Role.PARENT)
    return alpha


@pytest.mark.django_db
def test_the_public_home_page_renders_the_school(client, alpha_setup):
    response = client.get(reverse("public:home", args=["alpha"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert response.context["school"] == alpha_setup
    for text in (
        "Alpha Model School", "Learning with character",
        "A primary school in Saki, Oyo State.",
        "We have taught children in Saki since 1998.",
        "Knowledge and Character", "12 Market Road, Saki",
        "08030000000", "hello@alpha.example",
    ):
        assert text in content
    assert "Log out" not in content
    assert "Dashboard" not in content


@pytest.mark.django_db
def test_stats_are_real_and_ignore_inactive_and_other_school(
    client, alpha_setup, school_b, make_member
):
    _student(school_b, "Zainab")
    make_member(school_b, Role.TEACHER)

    response = client.get(reverse("public:home", args=["alpha"]))
    content = response.content.decode()

    assert response.context["stats"] == {"students": 2, "teachers": 1, "classes": 2}
    assert "Zainab" not in content
    assert "Beta School" not in content
    assert "Ade" not in content
    assert "Bola" not in content


@pytest.mark.django_db
def test_programmes_come_from_levels_and_classes(client, alpha_setup):
    response = client.get(reverse("public:home", args=["alpha"]))
    content = response.content.decode()

    assert response.context["programmes"] == [
        {"name": "Primary", "classes_label": "Primary 1 to Primary 6", "admissions_open": True}
    ]
    assert "Admissions are open for 2026/2027" in content
    assert "Admissions open" in content


@pytest.mark.django_db
def test_without_a_current_session_admissions_stay_a_contact_question(client, alpha):
    response = client.get(reverse("public:home", args=["alpha"]))
    content = response.content.decode()

    assert response.context["current_session"] is None
    assert "Admissions are open" not in content
    assert "Contact the school office to ask about admission." in content


@pytest.mark.django_db
def test_an_unfilled_school_hides_empty_sections(client, school_b):
    response = client.get(reverse("public:home", args=["beta"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert "Beta School" in content
    assert 'id="about"' not in content
    assert 'id="programmes"' not in content
    assert 'id="contact"' not in content
    assert "Programmes" not in content
    assert "Powered by Skulmark" in content
    assert response.context["stats"] == {"students": 0, "teachers": 0, "classes": 0}


@pytest.mark.django_db
def test_hero_and_about_photos_show_when_uploaded(client, alpha, make_photo):
    alpha.hero_photo.save("hero.jpg", make_photo(size=(1600, 800)), save=True)
    alpha.about_photo.save("about.jpg", make_photo(), save=True)

    content = client.get(reverse("public:home", args=["alpha"])).content.decode()

    assert alpha.hero_photo.url in content
    assert alpha.about_photo.url in content


@pytest.mark.django_db
def test_unknown_school_is_404(client):
    assert client.get(reverse("public:home", args=["missing"])).status_code == 404


@pytest.mark.django_db
def test_inactive_school_is_404(client, alpha):
    alpha.is_active = False
    alpha.save(update_fields=["is_active"])

    assert client.get(reverse("public:home", args=["alpha"])).status_code == 404


@pytest.mark.django_db
def test_post_is_not_allowed(client, alpha):
    assert client.post(reverse("public:home", args=["alpha"])).status_code == 405


@pytest.mark.django_db
def test_a_logged_in_member_of_another_school_gets_only_the_public_page(
    client, alpha_setup, school_b, login_as
):
    login_as(school_b, Role.OWNER)

    response = client.get(reverse("public:home", args=["alpha"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert "Alpha Model School" in content
    assert "Log out" not in content


# ----- Address resolution: path now, subdomain when a domain exists -----


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_a_localhost_subdomain_serves_the_school_public_page(client, alpha_setup):
    response = client.get("/", HTTP_HOST="alpha.localhost")
    content = response.content.decode()

    assert response.status_code == 200
    assert "Alpha Model School" in content
    assert "School Management Platform" not in content


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_an_inactive_school_subdomain_is_404(client, alpha):
    alpha.is_active = False
    alpha.save(update_fields=["is_active"])

    assert client.get("/", HTTP_HOST="alpha.localhost").status_code == 404


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_unknown_and_reserved_localhost_subdomains(client):
    assert client.get("/", HTTP_HOST="nosuch.localhost").status_code == 404

    home = client.get("/", HTTP_HOST="www.localhost")
    assert home.status_code == 200
    assert "School Management Platform" in home.content.decode()


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_login_and_health_keep_working_on_a_school_subdomain(client, alpha_setup):
    login = client.get(reverse("accounts:login"), HTTP_HOST="alpha.localhost")
    assert login.status_code == 200

    health = client.get(reverse("core:health"), HTTP_HOST="alpha.localhost")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "database": "ok"}


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_a_subdomain_with_a_schools_path_is_not_rewritten_twice(client, alpha_setup):
    response = client.get("/schools/alpha/", HTTP_HOST="alpha.localhost")

    assert response.status_code == 200
    assert "Alpha Model School" in response.content.decode()


@pytest.mark.django_db
# Works in production too: no DEBUG needed once a base domain is configured.
def test_a_subdomain_on_the_configured_base_domain(client, alpha_setup):
    hosts = ["localhost", ".localhost", "skulmark.com", ".skulmark.com"]
    with override_settings(PUBLIC_BASE_DOMAIN="skulmark.com", ALLOWED_HOSTS=hosts):
        response = client.get("/", HTTP_HOST="alpha.skulmark.com")
        nested = client.get("/", HTTP_HOST="alpha.alpha.skulmark.com")
        www = client.get("/", HTTP_HOST="www.skulmark.com")
        by_path = client.get("/schools/alpha/", HTTP_HOST="skulmark.com")

    assert response.status_code == 200
    assert "Alpha Model School" in response.content.decode()
    assert "School Management Platform" in nested.content.decode()
    assert "School Management Platform" in www.content.decode()
    assert by_path.status_code == 200
    assert "Alpha Model School" in by_path.content.decode()


@pytest.mark.django_db
def test_localhost_subdomains_only_resolve_in_debug(client, alpha_setup):
    with override_settings(DEBUG=False):
        response = client.get("/", HTTP_HOST="alpha.localhost")

    assert response.status_code == 200
    assert "School Management Platform" in response.content.decode()
