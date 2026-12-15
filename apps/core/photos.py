"""Profile photos: the size limit, the real-image check and the resize live here.

The file extension and the type the browser declares are guesses. Pillow
opening the bytes is evidence. Every photo is re-encoded to a JPEG no larger
than 512 px on its longest side, so a 4 MB phone picture never becomes a 4 MB
page, and the private B2 bucket does not fill up with camera originals.
"""

import io
import uuid

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils import timezone
from PIL import Image, UnidentifiedImageError

MAX_PHOTO_BYTES = 2 * 1024 * 1024
MAX_PHOTO_SIDE = 512
PHOTO_FORMAT = "JPEG"
PHOTO_QUALITY = 85
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}

TOO_BIG = "That photo is larger than 2 MB. Choose a smaller one."
NOT_AN_IMAGE = "That file is not a photo we can read. Use a JPEG, PNG or WebP picture."


def _upload_path(filename, folder):
    """A new file name per upload.

    Replacing a photo must not inherit the old file's URL (browsers and the CDN
    would keep serving the old face), so every upload gets its own key.
    """
    moment = timezone.now()
    return f"photos/{folder}/{moment:%Y}/{moment:%m}/{uuid.uuid4().hex}.jpg"


def user_photo_path(instance, filename):
    return _upload_path(filename, "users")


def student_photo_path(instance, filename):
    return _upload_path(filename, "students")


def validate_photo_size(value):
    """Guards the admin and any future form: a huge file never reaches storage."""
    size = getattr(value, "size", 0)
    if size > MAX_PHOTO_BYTES:
        raise ValidationError(TOO_BIG)


def read_photo(upload):
    """Validate an upload and return a resized, re-encoded JPEG.

    Raises ValidationError with a message meant for the person uploading, so
    callers never have to invent their own wording.
    """
    if upload is None:
        raise ValidationError("Choose a photo first.")
    size = getattr(upload, "size", None)
    if size is None or size > MAX_PHOTO_BYTES:
        raise ValidationError(TOO_BIG)
    try:
        upload.seek(0)
        with Image.open(upload) as image:
            if image.format not in ALLOWED_FORMATS:
                raise ValidationError(NOT_AN_IMAGE)
            image.load()
            picture = image.convert("RGB")
            picture.thumbnail((MAX_PHOTO_SIDE, MAX_PHOTO_SIDE))
            buffer = io.BytesIO()
            picture.save(
                buffer, format=PHOTO_FORMAT, quality=PHOTO_QUALITY, optimize=True
            )
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValidationError(NOT_AN_IMAGE) from exc
    return ContentFile(buffer.getvalue(), name="photo.jpg")
