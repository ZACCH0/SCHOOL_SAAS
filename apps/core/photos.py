"""Photos: the size limit, the real-image check and the resize live here.

The file extension and the type the browser declares are guesses. Pillow
opening the bytes is evidence. Every photo is re-encoded to a JPEG no larger
than its longest side allows (512 px for a face, 1600 px for a website
picture), so a 4 MB phone picture never becomes a 4 MB page, and the private
B2 bucket does not fill up with camera originals.

Gallery pictures are cropped to fill one fixed 4:3 frame (1200 x 900) edge
to edge, so every tile on the public pages lines up with no bars or borders.
Tall pictures are cropped from slightly above centre so faces stay in view.
Phone photos are turned upright first using their EXIF orientation tag.
"""

import io
import uuid

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils import timezone
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_PHOTO_BYTES = 2 * 1024 * 1024
MAX_PHOTO_SIDE = 512
# Website pictures (hero, about) need more width than a face but stay small.
WEBSITE_PHOTO_MAX_SIDE = 1600
# Every gallery picture is stored as this exact 4:3 frame, filled edge to edge.
GALLERY_PHOTO_SIZE = (1200, 900)
# Crop bias: 0.5 is centred; 0.12 keeps the top of a tall picture (faces).
GALLERY_CROP_CENTERING = (0.5, 0.12)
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


def school_hero_photo_path(instance, filename):
    return _upload_path(filename, "website/hero")


def school_about_photo_path(instance, filename):
    return _upload_path(filename, "website/about")


def gallery_photo_path(instance, filename):
    return _upload_path(filename, "website/gallery")


def validate_photo_size(value):
    """Guards the admin and any future form: a huge file never reaches storage."""
    size = getattr(value, "size", 0)
    if size > MAX_PHOTO_BYTES:
        raise ValidationError(TOO_BIG)


def _read_picture(upload):
    """Check an upload with Pillow and return it as an upright RGB image.

    Raises ValidationError with wording meant for the person uploading.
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
            # Phones store portrait shots sideways and tag the rotation in
            # EXIF. Re-encoding drops the tag, so turn the pixels first.
            return ImageOps.exif_transpose(image).convert("RGB")
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValidationError(NOT_AN_IMAGE) from exc


def _as_jpeg(picture):
    buffer = io.BytesIO()
    picture.save(buffer, format=PHOTO_FORMAT, quality=PHOTO_QUALITY, optimize=True)
    return ContentFile(buffer.getvalue(), name="photo.jpg")


def read_photo(upload, *, max_side=MAX_PHOTO_SIDE):
    """Validate an upload and return a resized, re-encoded JPEG.

    Raises ValidationError with a message meant for the person uploading, so
    callers never have to invent their own wording. ``max_side`` is the
    longest side kept; profile photos use the default, website pictures pass
    WEBSITE_PHOTO_MAX_SIDE.
    """
    picture = _read_picture(upload)
    picture.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    return _as_jpeg(picture)


def frame_gallery_picture(picture):
    """Crop an upright RGB picture to the solid 4:3 gallery frame as JPEG."""
    framed = ImageOps.fit(
        picture,
        GALLERY_PHOTO_SIZE,
        method=Image.Resampling.LANCZOS,
        centering=GALLERY_CROP_CENTERING,
    )
    return _as_jpeg(framed)


def read_gallery_photo(upload):
    """Validate a gallery upload and return a solid 4:3 JPEG filling the frame.

    The picture is cropped to GALLERY_PHOTO_SIZE (1200 x 900) edge to edge —
    no bars or borders. Tall pictures keep their upper part (faces), wide
    pictures keep their middle.
    """
    return frame_gallery_picture(_read_picture(upload))
