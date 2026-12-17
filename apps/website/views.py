from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_safe

from apps.schools.lookups import get_for_school_or_404
from apps.schools.permissions import MANAGE_STRUCTURE_ROLES, role_required

from .forms import GalleryPhotoForm, NewsPostForm, WebsiteSettingsForm
from .models import GalleryPhoto, NewsPost
from .selectors import (
    public_gallery,
    public_home_context,
    public_news,
    public_school,
    public_shell_context,
)
from .services import (
    add_gallery_photos,
    create_news_post,
    update_gallery_photo,
    update_news_post,
    update_website_settings,
)

manager_only = role_required(*MANAGE_STRUCTURE_ROLES)

INITIAL_FIELDS = (
    "headline", "tagline", "about", "admissions_text", "motto", "founded_year",
    "address", "phone", "email",
)


@require_safe
def school_home(request, slug):
    """The public home page of one active school. No login, no private data."""
    school = public_school(slug)
    if school is None:
        raise Http404("No such school.")
    return render(request, "public/school_home.html", public_home_context(school))


@require_safe
def public_gallery_page(request, slug):
    """Every published gallery picture of one active school."""
    school = public_school(slug)
    if school is None:
        raise Http404("No such school.")
    photos = list(public_gallery(school))
    context = public_shell_context(school)
    context.update({"photos": photos, "has_gallery": bool(photos)})
    return render(request, "public/gallery.html", context)


@require_safe
def public_news_page(request, slug):
    """Every published news post of one active school, in full."""
    school = public_school(slug)
    if school is None:
        raise Http404("No such school.")
    posts = list(public_news(school))
    context = public_shell_context(school)
    context.update({"posts": posts, "has_news": bool(posts)})
    return render(request, "public/news.html", context)


@require_safe
def public_admissions_page(request, slug):
    """How to apply for admission to one active school. No online form."""
    school = public_school(slug)
    if school is None:
        raise Http404("No such school.")
    return render(
        request, "public/admissions.html", public_shell_context(school)
    )


@manager_only
def settings_page(request):
    """Owner/admin: edit the text, contact details and pictures of their public page."""
    school = request.school
    initial = {name: getattr(school, name) for name in INITIAL_FIELDS}
    form = WebsiteSettingsForm(
        request.POST or None, request.FILES or None, initial=initial
    )
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            changes = update_website_settings(
                request,
                fields=data,
                hero_photo=data.get("hero_photo"),
                about_photo=data.get("about_photo"),
            )
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            if changes:
                messages.success(request, "Website page updated.")
            else:
                messages.info(request, "Nothing changed.")
            return redirect("website:settings")
    return render(
        request,
        "website/settings.html",
        {
            "form": form,
            "school": school,
            "public_url": reverse("public:home", args=[school.slug]),
        },
    )


@manager_only
def gallery_page(request):
    """Owner/admin: upload gallery pictures and see which ones are published."""
    school = request.school
    if request.method == "POST":
        try:
            created = add_gallery_photos(
                request, request.FILES.getlist("photos")
            )
        except ValidationError as exc:
            for message in exc.messages:
                messages.error(request, message)
        else:
            if len(created) == 1:
                messages.success(request, "Photo added.")
            else:
                messages.success(request, f"{len(created)} photos added.")
            return redirect("website:gallery")
    photos = list(GalleryPhoto.objects.for_school(school))
    return render(
        request,
        "website/gallery.html",
        {
            "photos": photos,
            "public_url": reverse("public:home", args=[school.slug]),
        },
    )


@manager_only
def gallery_edit(request, pk):
    """Owner/admin: change one gallery picture's caption or published state."""
    photo = get_for_school_or_404(GalleryPhoto, request, pk=pk)
    initial = {"caption": photo.caption, "is_published": photo.is_published}
    form = GalleryPhotoForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        changes = update_gallery_photo(
            request,
            photo,
            caption=data["caption"],
            is_published=data["is_published"],
        )
        if changes:
            messages.success(request, "Photo updated.")
        else:
            messages.info(request, "Nothing changed.")
        return redirect("website:gallery")
    return render(
        request, "website/gallery_edit.html", {"form": form, "photo": photo}
    )


@manager_only
def news_page(request):
    """Owner/admin: list the school's news posts with published state."""
    school = request.school
    posts = list(NewsPost.objects.for_school(school))
    return render(
        request,
        "website/news.html",
        {
            "posts": posts,
            "public_url": reverse("public:home", args=[school.slug]),
        },
    )


@manager_only
def news_create(request):
    """Owner/admin: write a new news post for the public website."""
    form = NewsPostForm(request.POST or None, initial={"is_published": True})
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            post = create_news_post(
                request,
                title=data["title"],
                body=data["body"],
                is_published=data["is_published"],
            )
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            if post.is_published:
                messages.success(request, "News post added.")
            else:
                messages.success(
                    request, "News post added. It is hidden from the public page."
                )
            return redirect("website:news")
    return render(
        request,
        "website/news_form.html",
        {"form": form, "post": None},
    )


@manager_only
def news_edit(request, pk):
    """Owner/admin: change a news post's text or whether it is published."""
    post = get_for_school_or_404(NewsPost, request, pk=pk)
    initial = {
        "title": post.title,
        "body": post.body,
        "is_published": post.is_published,
    }
    form = NewsPostForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            changes = update_news_post(
                request,
                post,
                title=data["title"],
                body=data["body"],
                is_published=data["is_published"],
            )
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            if changes:
                messages.success(request, "News post updated.")
            else:
                messages.info(request, "Nothing changed.")
            return redirect("website:news")
    return render(
        request,
        "website/news_form.html",
        {"form": form, "post": post},
    )
