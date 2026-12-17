"""Crop stored gallery pictures into the solid 4:3 frame (1200 x 900).

Run once after gallery uploads started cropping pictures to fill the frame,
so pictures uploaded before that fill their tiles edge to edge too. Pictures
already stored at exactly 1200 x 900 are skipped, so running the command
again is safe. Each changed picture gets a fresh file name and the old file
is removed after the row saves.
"""

import io

from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageOps

from apps.core.photos import GALLERY_PHOTO_SIZE, frame_gallery_picture
from apps.website.models import GalleryPhoto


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
                    if image.size == GALLERY_PHOTO_SIZE:
                        skipped += 1
                        continue
                    picture = ImageOps.exif_transpose(image).convert("RGB")
            except (OSError, ValueError) as exc:
                raise CommandError(f"Photo {photo.pk} could not be read: {exc}") from exc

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
                f"Would crop {remade} gallery photo(s); {skipped} already 1200 x 900."
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Cropped {remade} gallery photo(s); {skipped} already 1200 x 900."
                )
            )
