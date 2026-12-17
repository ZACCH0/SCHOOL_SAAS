from django.db import models

from apps.core.photos import gallery_photo_path, validate_photo_size
from apps.schools.models import ValidatedSchoolModel


class GalleryPhoto(ValidatedSchoolModel):
    """One picture in the school's public photo gallery.

    Hidden pictures stay in the manager (hide, never delete) and never appear
    on the public pages. Captions must not name children.
    """

    image = models.ImageField(
        upload_to=gallery_photo_path,
        validators=[validate_photo_size],
    )
    caption = models.CharField(max_length=200, blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["school", "is_published"])]

    def __str__(self):
        return self.caption or f"Gallery photo {self.pk}"


class NewsPost(ValidatedSchoolModel):
    """One news post on the school's public page.

    Hidden posts stay in the manager (hide, never delete) and never appear on
    the public pages.
    """

    title = models.CharField(max_length=200)
    body = models.TextField()
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["school", "is_published"])]

    def __str__(self):
        return self.title
