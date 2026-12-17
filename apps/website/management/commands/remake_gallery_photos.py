"""Crop stored gallery pictures into the solid 4:3 frame (1200 x 900).

Run once after gallery uploads started cropping pictures to fill the frame,
so pictures uploaded before that fill their tiles edge to edge too. Handles
old pictures in their original shapes and pictures that were briefly stored
inside a blurred-border frame (the sharp picture is cut out of the blurred
border first). Pictures already filling 1200 x 900 are skipped, so running
the command again is safe. Each changed picture gets a fresh file name and
the old file is removed after the row saves.
"""

import io

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageOps

from apps.core.photos import GALLERY_PHOTO_SIZE, frame_gallery_picture
from apps.website.models import GalleryPhoto

# A real border seam scored 14 or more in testing; picture content scored
# below 10. A pair must pass this on both sides to count as an old frame.
BAR_SEAM_MIN = 10.0


def _seam_scores(image):
    """Mean brightness jump across every column and row boundary."""
    width, height = image.size
    pixels = image.load()
    columns = [0.0] * width
    for x in range(1, width):
        total = 0
        count = 0
        for y in range(0, height, 3):
            total += abs(pixels[x, y] - pixels[x - 1, y])
            count += 1
        columns[x] = total / count
    rows = [0.0] * height
    for y in range(1, height):
        total = 0
        count = 0
        for x in range(0, width, 3):
            total += abs(pixels[x, y] - pixels[x, y - 1])
            count += 1
        rows[y] = total / count
    return columns, rows


def _best_symmetric_pair(scores, size):
    best_score = 0.0
    best_pair = None
    for start in range(1, size // 2):
        left = scores[start]
        for end in (size - start - 1, size - start):
            if 0 < end < size:
                score = min(left, scores[end])
                if score > best_score:
                    best_score = score
                    best_pair = (start, end)
    return best_score, best_pair


def blurred_border_box(image):
    """Return the sharp picture's box inside an old blurred-border frame.

    The old frame pasted the whole picture centred on a blurred copy of
    itself: a tall picture touched the top and bottom (vertical seams), a
    wide one touched the left and right (horizontal seams). Returns None
    when no border is found (the picture already fills the frame).
    """
    gray = image.convert("L")
    columns, rows = _seam_scores(gray)
    vertical_score, vertical = _best_symmetric_pair(columns, gray.width)
    horizontal_score, horizontal = _best_symmetric_pair(rows, gray.height)
    if vertical and vertical_score >= BAR_SEAM_MIN and vertical_score >= horizontal_score:
        start, end = vertical
        return (start, 0, end, image.height)
    if horizontal and horizontal_score >= BAR_SEAM_MIN:
        start, end = horizontal
        return (0, start, image.width, end)
    return None


class Command(BaseCommand):
    help = "Crop gallery photos to the solid 4:3 frame (1200 x 900)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Report how many pictures would be cropped without changing anything.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        remade = 0
        skipped = 0
        for photo in GalleryPhoto.objects.all().order_by("pk"):
            if not photo.image:
                continue
            with photo.image.open("rb") as handle:
                data = handle.read()
            try:
                with Image.open(io.BytesIO(data)) as image:
                    image.load()
                    picture = ImageOps.exif_transpose(image).convert("RGB")
            except (OSError, ValueError) as exc:
                raise CommandError(f"Photo {photo.pk} could not be read: {exc}") from exc

            if picture.size == GALLERY_PHOTO_SIZE:
                box = blurred_border_box(picture)
                if box is None:
                    skipped += 1
                    continue
                picture = picture.crop(box)

            if dry_run:
                remade += 1
                continue

            content = frame_gallery_picture(picture)
            old_name = photo.image.name
            storage = photo.image.storage
            photo.image.save("gallery.jpg", content, save=False)
            photo.save(update_fields=["image", "updated_at"])
            if old_name and old_name != photo.image.name:
                try:
                    storage.delete(old_name)
                except Exception as exc:  # old file stays as an orphan; row is fine
                    self.stderr.write(
                        f"Photo {photo.pk}: could not delete old file {old_name}: {exc}"
                    )
            remade += 1

        if dry_run:
            self.stdout.write(
                f"Would crop {remade} gallery photo(s); {skipped} already fill 1200 x 900."
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Cropped {remade} gallery photo(s); {skipped} already fill 1200 x 900."
                )
            )
