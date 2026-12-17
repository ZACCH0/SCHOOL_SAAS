"""The public admissions info page: real school data only, no online form,
and the 'Apply now' buttons lead to it."""

from datetime import date

import pytest
from django.test import override_settings
from django.urls import reverse

from apps.classes.models import Level, SchoolClass
from apps.students.models import Student


@pytest.fixture
def site(school_a):
    school_a.name = "Alpha Model School"
    school_a.phone = "08030000000"
    school_a.email = "hello@alpha.example"
    school_a.address = "12 Market Road, Saki"
    school_a.admissions_text = (
        "Collect an application form from the school office.\n\n"
        "Bring the birth certificate and last report card."
    )
    school_a.save()
    return school_a


def add_classes(school):
    level = Level.objects.create(school=school, name="Primary", order=1)
    SchoolClass.objects.create(school=school, level=level, name="Primary 1", order=1)
    SchoolClass.objects.create(school=school, level=level, name="Primary 6", order=6)


@pytest.mark.django_db
def test_the_public_admissions_page_renders_the_school_text_and_contact(client, site):
    response = client.get(reverse("public:admissions", args=["alpha"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert response.context["school"] == site
    for text in (
        "Alpha Model School",
        "Admissions",
        "Collect an application form from the school office.",
        "Bring the birth certificate and last report card.",
        "12 Market Road, Saki",
        "08030000000",
        "hello@alpha.example",
        "Powered by Skulmark",
    ):
        assert text in content
    assert 'href="tel:08030000000"' in content
    assert 'href="mailto:hello@alpha.example"' in content
    assert reverse("public:home", args=["alpha"]) in content
    assert "Log out" not in content
    assert "Dashboard" not in content


@pytest.mark.django_db
def test_admissions_text_is_escaped_and_keeps_paragraphs(client, site):
    site.admissions_text = "First paragraph.\n\nSecond <b>paragraph</b>."
    site.save(update_fields=["admissions_text"])

    content = client.get(reverse("public:admissions", args=["alpha"])).content.decode()

    assert "<p>First paragraph.</p>" in content
    assert "<p>Second &lt;b&gt;paragraph&lt;/b&gt;.</p>" in content
    assert "<b>paragraph</b>" not in content


@pytest.mark.django_db
def test_with_a_current_session_admissions_are_open_and_classes_show(
    client, site, make_session
):
    make_session(site, name="2026/2027", current=True)
    add_classes(site)

    response = client.get(reverse("public:admissions", args=["alpha"]))
    content = response.content.decode()

    assert response.context["current_session"].name == "2026/2027"
    assert "Admissions are open for 2026/2027" in content
    assert "Primary" in content
    assert "Primary 1 to Primary 6" in content
    assert "Admissions open" in content


@pytest.mark.django_db
def test_without_a_current_session_the_page_asks_to_contact_the_office(
    client, site
):
    add_classes(site)

    response = client.get(reverse("public:admissions", args=["alpha"]))
    content = response.content.decode()

    assert response.context["current_session"] is None
    assert "Admissions are open" not in content
    assert "Contact the school office to ask about admission." in content
    assert "Primary 1 to Primary 6" in content
    assert ">Admissions open<" not in content


@pytest.mark.django_db
def test_without_admissions_text_the_section_is_hidden(client, site):
    site.admissions_text = ""
    site.save(update_fields=["admissions_text"])

    content = client.get(reverse("public:admissions", args=["alpha"])).content.decode()

    assert 'id="admissions-info"' not in content
    assert "Admissions information" not in content


@pytest.mark.django_db
def test_an_empty_school_still_gets_a_simple_admissions_page(client, school_b):
    response = client.get(reverse("public:admissions", args=["beta"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert "Beta School" in content
    assert "Contact the school office to ask about admission." in content
    assert 'id="admissions-info"' not in content
    assert 'id="classes"' not in content
    assert 'id="contact"' not in content
    assert "Powered by Skulmark" in content


@pytest.mark.django_db
def test_other_schools_text_and_private_records_never_appear(client, site, school_b):
    school_b.name = "Beta School"
    school_b.admissions_text = "Beta private admissions text"
    school_b.save()
    Student.objects.create(
        school=site, first_name="Ade", last_name="Pupil", sex="male",
        date_of_birth=date(2018, 1, 1), admission_number="ADM-1",
    )

    content = client.get(reverse("public:admissions", args=["alpha"])).content.decode()

    assert "Beta private admissions text" not in content
    assert "Beta School" not in content
    assert "Ade" not in content
    assert "Pupil" not in content


@pytest.mark.django_db
def test_unknown_and_inactive_school_admissions_pages_are_404(client, site):
    assert client.get(reverse("public:admissions", args=["missing"])).status_code == 404

    site.is_active = False
    site.save(update_fields=["is_active"])
    assert client.get(reverse("public:admissions", args=["alpha"])).status_code == 404


@pytest.mark.django_db
def test_public_admissions_rejects_post(client, site):
    assert client.post(reverse("public:admissions", args=["alpha"])).status_code == 405


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_a_localhost_subdomain_serves_the_public_admissions_page(client, site):
    response = client.get("/admissions/", HTTP_HOST="alpha.localhost")

    assert response.status_code == 200
    assert "Collect an application form from the school office." in response.content.decode()


@pytest.mark.django_db
def test_apply_now_and_apply_for_admission_buttons_point_to_the_admissions_page(
    client, site
):
    admissions_url = reverse("public:admissions", args=["alpha"])
    home = client.get(reverse("public:home", args=["alpha"])).content.decode()
    admissions = client.get(admissions_url).content.decode()

    assert admissions_url == "/schools/alpha/admissions/"
    assert home.count(f'href="{admissions_url}"') >= 3
    assert 'href="#admissions"' not in home
    assert f'href="{admissions_url}"' in admissions
    for label in ("Apply now", "Apply for admission"):
        assert label in home
