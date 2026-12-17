"""The school news manager and public news pages, plus the tenant rules."""

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import override_settings
from django.urls import reverse

from apps.audit.models import AuditLog
from apps.schools.models import Membership
from apps.website.models import NewsPost
from apps.website.services import create_news_post, update_news_post

Role = Membership.Role
CREATED = "website.news_post_created"
UPDATED = "website.news_post_updated"


@pytest.fixture
def site(school_a):
    school_a.name = "Alpha Model School"
    school_a.save()
    return school_a


def make_post(
    school, *, title="Sports day", body="We held our sports day.", is_published=True
):
    return NewsPost.objects.create(
        school=school, title=title, body=body, is_published=is_published
    )


def post_payload(**overrides):
    data = {
        "title": "Admissions are open",
        "body": "Visit the school office to collect a form.",
        "is_published": "on",
    }
    data.update(overrides)
    return data


# ----- The model and public pages -----


@pytest.mark.django_db
def test_news_posts_are_school_scoped(site, school_b):
    alpha_post = make_post(site, title="Alpha news")
    beta_post = make_post(school_b, title="Beta news")

    assert list(NewsPost.objects.for_school(site)) == [alpha_post]
    assert list(NewsPost.objects.for_school(school_b)) == [beta_post]


@pytest.mark.django_db
def test_without_published_posts_the_news_section_and_link_are_hidden(client, site):
    hidden = make_post(site, title="Draft notice", is_published=False)

    content = client.get(reverse("public:home", args=["alpha"])).content.decode()

    assert 'id="news"' not in content
    assert "Latest news" not in content
    assert reverse("public:news", args=["alpha"]) not in content
    assert "News" not in content
    assert hidden.title not in content


@pytest.mark.django_db
def test_home_shows_the_three_newest_published_posts_only(
    client, site, school_b
):
    posts = [
        make_post(site, title=f"Notice {index}", body=f"Body {index}")
        for index in range(1, 6)
    ]
    hidden = make_post(site, title="Draft notice", is_published=False)
    other = make_post(school_b, title="Beta notice")

    content = client.get(reverse("public:home", args=["alpha"])).content.decode()

    assert 'id="news"' in content
    assert "Latest news" in content
    newest_three = [posts[4], posts[3], posts[2]]
    for post in newest_three:
        assert post.title in content
        assert f"{reverse('public:news', args=['alpha'])}#post-{post.pk}" in content
    for older in posts[:2]:
        assert older.title not in content
    # The home page lists titles and dates only; the full text lives on News.
    assert "Body 5" not in content
    assert hidden.title not in content
    assert other.title not in content
    assert reverse("public:news", args=["alpha"]) in content
    assert "All news" in content
    assert content.index(posts[4].title) < content.index(posts[3].title)
    assert content.index(posts[3].title) < content.index(posts[2].title)


@pytest.mark.django_db
def test_full_news_page_lists_every_published_post_in_full(client, site, school_b):
    posts = [
        make_post(site, title=f"Notice {index}", body=f"Full text {index}")
        for index in range(1, 5)
    ]
    hidden = make_post(site, title="Draft notice", is_published=False)
    other = make_post(school_b, title="Beta notice")

    response = client.get(reverse("public:news", args=["alpha"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert len(response.context["posts"]) == 4
    for post in posts:
        assert f'id="post-{post.pk}"' in content
        assert post.title in content
        assert post.body in content
        stamp = f"{post.created_at.day} {post.created_at:%b %Y}"
        assert stamp in content
    assert hidden.title not in content
    assert other.title not in content
    assert reverse("public:home", args=["alpha"]) in content
    assert "Latest news" not in content


@pytest.mark.django_db
def test_post_text_is_escaped_and_paragraphs_are_kept(client, site):
    make_post(
        site,
        title="<script>alert(1)</script>",
        body="First paragraph.\n\nSecond <b>paragraph</b>.",
    )

    for name in ("public:home", "public:news"):
        content = client.get(reverse(name, args=["alpha"])).content.decode()
        assert "<script>alert(1)</script>" not in content
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in content

    news = client.get(reverse("public:news", args=["alpha"])).content.decode()
    assert "<p>First paragraph.</p>" in news
    assert "<p>Second &lt;b&gt;paragraph&lt;/b&gt;.</p>" in news


@pytest.mark.django_db
def test_news_page_without_posts_says_so(client, site):
    response = client.get(reverse("public:news", args=["alpha"]))
    content = response.content.decode()

    assert response.status_code == 200
    assert "No news yet" in content
    assert "Alpha Model School" in content


@pytest.mark.django_db
def test_unknown_and_inactive_school_news_pages_are_404(client, site):
    assert client.get(reverse("public:news", args=["missing"])).status_code == 404
    site.is_active = False
    site.save(update_fields=["is_active"])
    assert client.get(reverse("public:news", args=["alpha"])).status_code == 404


@pytest.mark.django_db
def test_public_news_rejects_post(client, site):
    assert client.post(reverse("public:news", args=["alpha"])).status_code == 405


@pytest.mark.django_db
@override_settings(DEBUG=True)
def test_a_localhost_subdomain_serves_the_public_news_page(client, site):
    make_post(site, title="From the subdomain")

    response = client.get("/news/", HTTP_HOST="alpha.localhost")

    assert response.status_code == 200
    assert "From the subdomain" in response.content.decode()
    assert "Log out" not in response.content.decode()


@pytest.mark.django_db
def test_public_header_links_to_news_and_gallery_when_both_exist(client, site):
    from apps.website.test_gallery import make_gallery_photo

    make_gallery_photo(site, caption="Assembly")
    make_post(site, title="Sports day")

    home = client.get(reverse("public:home", args=["alpha"])).content.decode()
    news = client.get(reverse("public:news", args=["alpha"])).content.decode()
    gallery = client.get(reverse("public:gallery", args=["alpha"])).content.decode()

    for content in (home, news, gallery):
        assert reverse("public:news", args=["alpha"]) in content
        assert reverse("public:gallery", args=["alpha"]) in content
        assert ">News</a>" in content
        assert ">Gallery</a>" in content


# ----- Who may open the manager -----


@pytest.mark.django_db
def test_anonymous_visitor_is_sent_to_login(client, site):
    post = make_post(site)

    for url in (
        reverse("website:news"),
        reverse("website:news_create"),
        reverse("website:news_edit", args=[post.pk]),
    ):
        response = client.get(url)
        assert response.status_code == 302
        assert "/accounts/login/" in response.url


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.TEACHER, Role.BURSAR, Role.PARENT, Role.STUDENT])
def test_other_roles_cannot_use_the_news_manager(client, site, login_as, role):
    post = make_post(site, title="Original")

    login_as(site, role)
    assert client.get(reverse("website:news")).status_code == 403
    assert client.get(reverse("website:news_create")).status_code == 403
    assert client.post(reverse("website:news_create"), post_payload()).status_code == 403
    assert client.get(reverse("website:news_edit", args=[post.pk])).status_code == 403
    response = client.post(
        reverse("website:news_edit", args=[post.pk]),
        post_payload(title="Hacked", is_published=""),
    )
    assert response.status_code == 403

    post.refresh_from_db()
    assert post.title == "Original"
    assert post.is_published is True
    assert NewsPost.objects.for_school(site).count() == 1
    assert not AuditLog.objects.filter(action__startswith="website.news").exists()


@pytest.mark.django_db
@pytest.mark.parametrize("role", [Role.OWNER, Role.ADMIN])
def test_owner_and_admin_open_the_news_manager(client, site, login_as, role):
    login_as(site, role)

    response = client.get(reverse("website:news"))
    content = response.content.decode()

    assert response.status_code == 200
    assert "School news" in content
    assert "No news yet" in content
    assert reverse("website:news_create") in content
    assert reverse("website:settings") in content
    assert reverse("website:gallery") in content
    assert 'href="/schools/alpha/"' in content


@pytest.mark.django_db
def test_managers_see_posts_with_status_and_edit_link(client, site, login_as):
    shown = make_post(site, title="On the site")
    hidden = make_post(site, title="Not on the site", is_published=False)
    login_as(site, Role.OWNER)

    content = client.get(reverse("website:news")).content.decode()

    assert "On the site" in content
    assert "Not on the site" in content
    assert "On website" in content
    assert "Hidden" in content
    assert reverse("website:news_edit", args=[shown.pk]) in content
    assert reverse("website:news_edit", args=[hidden.pk]) in content
    assert "No news yet" not in content


@pytest.mark.django_db
def test_settings_and_gallery_pages_link_to_news(client, site, login_as):
    login_as(site, Role.OWNER)

    for name in ("website:settings", "website:gallery"):
        content = client.get(reverse(name)).content.decode()
        assert reverse("website:news") in content
        assert "School news" in content


# ----- Creating -----


@pytest.mark.django_db
def test_new_post_form_defaults_to_published(client, site, login_as):
    login_as(site, Role.OWNER)

    content = client.get(reverse("website:news_create")).content.decode()

    assert "New news post" in content
    assert 'name="title"' in content
    assert 'name="body"' in content
    assert 'name="is_published"' in content
    assert "checked" in content
    assert reverse("website:news") in content


@pytest.mark.django_db
def test_owner_creates_a_published_post_it_is_live_and_audited(
    client, site, school_b, login_as
):
    membership = login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:news_create"),
        post_payload(title="  Admissions open  ", body="  Visit the office.\n\nThank you.  "),
        follow=True,
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "News post added." in content
    post = NewsPost.objects.for_school(site).get()
    assert post.school == site
    assert post.title == "Admissions open"
    assert post.body == "Visit the office.\n\nThank you."
    assert post.is_published is True
    entry = AuditLog.objects.get(action=CREATED)
    assert entry.school == site
    assert entry.actor == membership.user
    assert entry.target_type == "website.NewsPost"
    assert entry.target_id == str(post.pk)
    assert entry.metadata == {"title": "Admissions open", "is_published": True}
    assert not NewsPost.objects.for_school(school_b).exists()

    home = client.get(reverse("public:home", args=["alpha"])).content.decode()
    news = client.get(reverse("public:news", args=["alpha"])).content.decode()
    assert "Admissions open" in home
    assert "Admissions open" in news
    assert "<p>Visit the office.</p>" in news
    assert "<p>Thank you.</p>" in news


@pytest.mark.django_db
def test_admin_can_create_a_hidden_post(client, site, login_as):
    login_as(site, Role.ADMIN)

    response = client.post(
        reverse("website:news_create"),
        post_payload(is_published="", title="Draft notice"),
        follow=True,
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "News post added. It is hidden from the public page." in content
    assert "Hidden" in content
    post = NewsPost.objects.for_school(site).get()
    assert post.is_published is False
    entry = AuditLog.objects.get(action=CREATED)
    assert entry.metadata == {"title": "Draft notice", "is_published": False}

    home = client.get(reverse("public:home", args=["alpha"])).content.decode()
    news = client.get(reverse("public:news", args=["alpha"])).content.decode()
    assert "Draft notice" not in home
    assert "Draft notice" not in news
    assert "No news yet" in news


@pytest.mark.django_db
@pytest.mark.parametrize(
    "overrides",
    [{"title": ""}, {"title": "   "}, {"body": ""}, {"body": "   "}],
)
def test_a_post_needs_a_title_and_a_body(client, site, login_as, overrides):
    login_as(site, Role.OWNER)

    response = client.post(reverse("website:news_create"), post_payload(**overrides))

    # The form strips whitespace, so a blank or spaces-only field is "required".
    assert response.status_code == 200
    assert "This field is required." in response.content.decode()
    assert not NewsPost.objects.exists()
    assert not AuditLog.objects.filter(action=CREATED).exists()


@pytest.mark.django_db
def test_a_too_long_title_is_refused(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:news_create"), post_payload(title="x" * 201)
    )

    assert response.status_code == 200
    assert not NewsPost.objects.exists()
    assert not AuditLog.objects.filter(action=CREATED).exists()


@pytest.mark.django_db
def test_posts_are_created_in_the_actors_school_only(client, site, school_b, login_as):
    login_as(school_b, Role.OWNER)

    response = client.post(
        reverse("website:news_create"), post_payload(title="Beta notice"), follow=True
    )

    assert response.status_code == 200
    assert not NewsPost.objects.for_school(site).exists()
    post = NewsPost.objects.for_school(school_b).get()
    assert post.school == school_b
    assert AuditLog.objects.get(action=CREATED).school == school_b


# ----- Editing -----


@pytest.mark.django_db
def test_edit_page_is_prefilled_and_links_back(client, site, login_as):
    post = make_post(site, title="My headline", body="My full text.")
    login_as(site, Role.OWNER)

    response = client.get(reverse("website:news_edit", args=[post.pk]))
    content = response.content.decode()

    assert response.status_code == 200
    assert "Edit news post" in content
    assert "My headline" in content
    assert "My full text." in content
    assert reverse("website:news") in content


@pytest.mark.django_db
def test_owner_edits_a_post_and_hides_it_then_it_leaves_the_public_pages(
    client, site, login_as
):
    post = make_post(site, title="Old title", body="Old body.")
    membership = login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:news_edit", args=[post.pk]),
        post_payload(title="New title", body="New body.", is_published=""),
        follow=True,
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "News post updated." in content
    post.refresh_from_db()
    assert post.title == "New title"
    assert post.body == "New body."
    assert post.is_published is False
    entry = AuditLog.objects.get(action=UPDATED)
    assert entry.school == site
    assert entry.actor == membership.user
    assert entry.metadata == {"fields": ["title", "body", "is_published"]}

    home = client.get(reverse("public:home", args=["alpha"])).content.decode()
    news = client.get(reverse("public:news", args=["alpha"])).content.decode()
    assert "New title" not in home
    assert "New title" not in news
    assert "New body." not in news


@pytest.mark.django_db
def test_admin_can_publish_a_hidden_post_again(client, site, login_as):
    post = make_post(site, title="Hidden notice", body="Text.", is_published=False)
    login_as(site, Role.ADMIN)

    response = client.post(
        reverse("website:news_edit", args=[post.pk]),
        post_payload(title="Hidden notice", body="Text."),
        follow=True,
    )

    assert response.status_code == 200
    assert "News post updated." in response.content.decode()
    post.refresh_from_db()
    assert post.is_published is True
    content = client.get(reverse("public:news", args=["alpha"])).content.decode()
    assert "Hidden notice" in content


@pytest.mark.django_db
def test_unchanged_edit_says_nothing_changed_and_writes_no_audit(
    client, site, login_as
):
    post = make_post(site, title="Same", body="Same body.")
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:news_edit", args=[post.pk]),
        post_payload(title="  Same  ", body="Same body."),
        follow=True,
    )

    assert response.status_code == 200
    assert "Nothing changed." in response.content.decode()
    assert not AuditLog.objects.filter(action=UPDATED).exists()


@pytest.mark.django_db
def test_editing_a_post_to_an_empty_title_shows_an_error(client, site, login_as):
    post = make_post(site, title="Keep me", body="Keep this body.")
    login_as(site, Role.OWNER)

    response = client.post(
        reverse("website:news_edit", args=[post.pk]),
        post_payload(title="   ", body="New body."),
    )

    assert response.status_code == 200
    assert "This field is required." in response.content.decode()
    post.refresh_from_db()
    assert post.title == "Keep me"
    assert post.body == "Keep this body."
    assert not AuditLog.objects.filter(action=UPDATED).exists()


@pytest.mark.django_db
def test_another_schools_post_cannot_be_opened_or_edited_by_id(
    client, site, school_b, login_as
):
    other = make_post(school_b, title="Beta headline", body="Beta body.")
    login_as(site, Role.OWNER)

    page = client.get(reverse("website:news_edit", args=[other.pk]))
    response = client.post(
        reverse("website:news_edit", args=[other.pk]),
        post_payload(title="Hacked", body="Hacked", is_published=""),
    )

    assert page.status_code == 404
    assert response.status_code == 404
    other.refresh_from_db()
    assert other.title == "Beta headline"
    assert other.body == "Beta body."
    assert other.is_published is True
    assert not AuditLog.objects.filter(action=UPDATED).exists()


@pytest.mark.django_db
def test_a_non_numeric_post_id_is_404(client, site, login_as):
    login_as(site, Role.OWNER)

    response = client.get("/website/news/not-a-number/edit/")

    assert response.status_code == 404


# ----- The services enforce the same rules -----


@pytest.mark.django_db
def test_a_teacher_cannot_call_the_news_services_directly(make_request, site):
    request = make_request(site, role=Role.TEACHER)
    post = make_post(site, title="Original")

    with pytest.raises(PermissionDenied):
        create_news_post(request, title="Hacked", body="Hacked", is_published=True)
    with pytest.raises(PermissionDenied):
        update_news_post(
            request, post, title="Hacked", body="Hacked", is_published=False
        )

    assert NewsPost.objects.for_school(site).count() == 1
    post.refresh_from_db()
    assert post.title == "Original"
    assert post.is_published is True
    assert not AuditLog.objects.filter(action__startswith="website.news").exists()


@pytest.mark.django_db
def test_the_update_service_refuses_another_schools_post(make_request, site, school_b):
    request = make_request(site, role=Role.OWNER)
    other = make_post(school_b, title="Beta")

    with pytest.raises(PermissionDenied):
        update_news_post(
            request, other, title="Hacked", body="Hacked", is_published=False
        )

    other.refresh_from_db()
    assert other.title == "Beta"
    assert other.is_published is True
    assert not AuditLog.objects.filter(action=UPDATED).exists()


@pytest.mark.django_db
def test_the_create_service_uses_request_school_and_needs_a_title_and_body(
    make_request, site, school_b
):
    request = make_request(site, role=Role.OWNER)

    with pytest.raises(ValidationError):
        create_news_post(request, title="  ", body="Body", is_published=True)
    with pytest.raises(ValidationError):
        create_news_post(request, title="Title", body="  ", is_published=True)
    assert not NewsPost.objects.exists()
    assert not AuditLog.objects.filter(action=CREATED).exists()

    post = create_news_post(
        request, title="  Sports day  ", body="  We won.  ", is_published=False
    )

    assert post.school == site
    assert post.title == "Sports day"
    assert post.body == "We won."
    assert post.is_published is False
    assert not NewsPost.objects.for_school(school_b).exists()
    assert AuditLog.objects.get(action=CREATED).school == site
