"""Changing what the school's public home page says and shows.

Only the school office (owner/admin) may do this, only for their own school
(taken from ``request.school``), and every change is audited in the same
transaction. Photos go through the same Pillow check as profile photos and
are shrunk to WEBSITE_PHOTO_MAX_SIDE; gallery photos are remade into a fixed
4:3 frame (see apps.core.photos.read_gallery_photo). A fresh file name is
generated per upload so a replaced picture never shows a cached old one.
"""

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from apps.audit.services import record
from apps.core.photos import (
    WEBSITE_PHOTO_MAX_SIDE,
    read_gallery_photo,
    read_photo,
)
from apps.schools.permissions import MANAGE_STRUCTURE_ROLES, require_role
from apps.schools.service_helpers import ensure_owned

from .models import GalleryPhoto, NewsPost

TEXT_FIELDS = (
    "headline", "tagline", "about", "admissions_text", "founded_year",
    "motto", "address", "phone", "email",
)


def _photo_content(upload, label):
    try:
        return read_photo(upload, max_side=WEBSITE_PHOTO_MAX_SIDE)
    except ValidationError as exc:
        raise ValidationError(f"{label}: {' '.join(exc.messages)}") from exc


def _gallery_content(upload, label):
    try:
        return read_gallery_photo(upload)
    except ValidationError as exc:
        raise ValidationError(f"{label}: {' '.join(exc.messages)}") from exc


@transaction.atomic
def update_website_settings(request, *, fields, hero_photo=None, about_photo=None):
    """Save public-page text and optional new pictures for request.school.

    Returns the list of fields that actually changed (empty when nothing did).
    Both photos are validated before either is stored, so a bad about photo
    does not leave a new hero photo behind.
    """
    require_role(request, MANAGE_STRUCTURE_ROLES)
    school = request.school
    if school is None:
        raise PermissionDenied

    prepared = {}
    if hero_photo is not None:
        prepared["hero_photo"] = _photo_content(hero_photo, "Hero photo")
    if about_photo is not None:
        prepared["about_photo"] = _photo_content(about_photo, "About photo")

    changes = []
    for name in TEXT_FIELDS:
        if name not in fields:
            continue
        value = fields[name]
        if isinstance(value, str):
            value = value.strip()
        if getattr(school, name) != value:
            setattr(school, name, value)
            changes.append(name)

    for name, content in prepared.items():
        getattr(school, name).save(f"{name}.jpg", content, save=False)
        changes.append(name)

    if not changes:
        return []
    school.save()
    record(request, "website.settings_updated", target=school, fields=changes)
    return changes


@transaction.atomic
def add_gallery_photos(request, uploads, *, caption=""):
    """Add one or more pictures to request.school's public gallery.

    Every file is checked before any is stored, so one bad file in a batch
    leaves the gallery untouched. Returns the created GalleryPhoto rows.
    """
    require_role(request, MANAGE_STRUCTURE_ROLES)
    school = request.school
    if school is None:
        raise PermissionDenied

    uploads = [upload for upload in (uploads or []) if upload is not None]
    if not uploads:
        raise ValidationError("Choose at least one photo first.")

    prepared = []
    for upload in uploads:
        label = getattr(upload, "name", "") or "Photo"
        prepared.append(_gallery_content(upload, label))

    caption = (caption or "").strip()
    created = []
    for content in prepared:
        photo = GalleryPhoto(school=school, caption=caption, is_published=True)
        photo.image.save("gallery.jpg", content, save=False)
        photo.save()
        created.append(photo)

    record(
        request,
        "website.gallery_photos_added",
        target=school,
        count=len(created),
        photo_ids=[photo.pk for photo in created],
    )
    return created


@transaction.atomic
def update_gallery_photo(request, photo, *, caption, is_published):
    """Change a gallery picture's caption or whether the public page shows it.

    Returns the list of fields that actually changed (empty when nothing did).
    """
    require_role(request, MANAGE_STRUCTURE_ROLES)
    ensure_owned(request, photo)

    caption = (caption or "").strip()
    is_published = bool(is_published)
    changes = []
    if photo.caption != caption:
        photo.caption = caption
        changes.append("caption")
    if photo.is_published != is_published:
        photo.is_published = is_published
        changes.append("is_published")

    if not changes:
        return []
    photo.save()
    record(
        request, "website.gallery_photo_updated", target=photo, fields=changes
    )
    return changes


def _clean_news_text(title, body):
    title = (title or "").strip()
    body = (body or "").strip()
    if not title:
        raise ValidationError("Give the news post a title.")
    if not body:
        raise ValidationError("Write the news post before saving it.")
    return title, body


@transaction.atomic
def create_news_post(request, *, title, body, is_published=True):
    """Add a news post to request.school's public page.

    Published immediately unless is_published is False; the wording for the
    office comes from the caller. Returns the created NewsPost.
    """
    require_role(request, MANAGE_STRUCTURE_ROLES)
    school = request.school
    if school is None:
        raise PermissionDenied

    title, body = _clean_news_text(title, body)
    post = NewsPost(
        school=school,
        title=title,
        body=body,
        is_published=bool(is_published),
    )
    post.save()
    record(
        request,
        "website.news_post_created",
        target=post,
        title=post.title,
        is_published=post.is_published,
    )
    return post


@transaction.atomic
def update_news_post(request, post, *, title, body, is_published):
    """Change a news post's title, text or whether the public page shows it.

    Returns the list of fields that actually changed (empty when nothing did).
    """
    require_role(request, MANAGE_STRUCTURE_ROLES)
    ensure_owned(request, post)

    title, body = _clean_news_text(title, body)
    is_published = bool(is_published)
    changes = []
    for name, value in (
        ("title", title),
        ("body", body),
        ("is_published", is_published),
    ):
        if getattr(post, name) != value:
            setattr(post, name, value)
            changes.append(name)

    if not changes:
        return []
    post.save()
    record(
        request, "website.news_post_updated", target=post, fields=changes
    )
    return changes
