"""Changing what the school's public home page says and shows.

Only the school office (owner/admin) may do this, only for their own school
(taken from ``request.school``), and every change is audited in the same
transaction. Photos go through the same Pillow check as profile photos and
are shrunk to WEBSITE_PHOTO_MAX_SIDE; a fresh file name is generated per
upload so a replaced picture never shows a cached old one.
"""

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from apps.audit.services import record
from apps.core.photos import WEBSITE_PHOTO_MAX_SIDE, read_photo
from apps.schools.permissions import MANAGE_STRUCTURE_ROLES, require_role

TEXT_FIELDS = (
    "headline", "tagline", "about", "founded_year",
    "motto", "address", "phone", "email",
)


def _photo_content(upload, label):
    try:
        return read_photo(upload, max_side=WEBSITE_PHOTO_MAX_SIDE)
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
