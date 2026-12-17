"""Re-make stored gallery pictures into the fixed 4:3 frame.

Run once after gallery uploads started framing pictures at 1200 x 900, so
pictures uploaded before that line up with new ones. A picture that is
already exactly 1200 x 900 is skipped, so running the command again is safe.
Each remade picture gets a fresh file name (so a browser or signed URL never
keeps serving the old shape) and the old file is removed after the row saves.
"""

import io

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image

from apps.core.photos import GALLERY_PHOTO_SIZE, read_gallery_photo
from apps.website.models import GalleryPhoto


class Command(BaseCommand):
    help = "Re-make gallery photos as uniform 4:3 frames (1200 x 900)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Report how many pictures would be remade without changing anything.",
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
            with Image.open(io.BytesIO(data)) as image:
                if image.size == GALLERY_PHOTO_SIZE:
                    skipped += 1
                    continue
            if dry_run:
                remade += 1
                continue
            try:
                content = read_gallery_photo(ContentFile(data))
            except ValidationError as exc:
                raise CommandError(
                    f"Photo {photo.pk} could not be read: {' '.join(exc.messages)}"
                ) from exc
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
                f"Would remake {remade} gallery photo(s); {skipped} already 1200 x 900."
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Remade {remade} gallery photo(s); {skipped} already 1200 x 900."
                )
            )
