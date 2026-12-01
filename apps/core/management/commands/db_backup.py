"""Database backup. T16 security hardening, extended by T18.

Writes a portable JSON dump of the whole database with Django's dumpdata
(re-creatable with loaddata), rotates old files, and refuses to run when
DEBUG is on unless forced — backups belong on a real deployment machine.

With ``--upload`` the dump goes to the S3-compatible bucket (Backblaze B2),
the local copy is deleted, and old remote copies are rotated. The nightly
schedule is a GitHub Actions workflow because Render Free has no cron jobs.
"""

import logging
from datetime import datetime
from io import StringIO
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

logger = logging.getLogger("platform")

BACKUP_PREFIX = "school-saas-backup-"
REMOTE_PREFIX = "backups/"


def _setting(name, default=""):
    """Read an optional setting without assuming production.py was loaded."""
    return getattr(settings, name, default)


class Command(BaseCommand):
    help = "Dump the database to a JSON file, rotate old backups, optionally upload."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dir",
            default=getattr(settings, "BACKUP_DIR", None) or str(settings.BASE_DIR / "backups"),
            help="Target folder (default: BACKUP_DIR from env, else ./backups).",
        )
        parser.add_argument(
            "--keep",
            type=int,
            default=7,
            help="How many backup files to keep (default: 7).",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Allow running even while DEBUG is on (dev convenience).",
        )
        parser.add_argument(
            "--upload",
            action="store_true",
            help="Upload to the S3-compatible bucket and rotate remote copies.",
        )
        parser.add_argument(
            "--bucket",
            default="",
            help="Bucket for --upload (default: BACKUP_BUCKET from env).",
        )

    def handle(self, *args, **options):
        if settings.DEBUG and not options["force"]:
            raise CommandError(
                "Refusing to back up while DEBUG is on. Use --force in development."
            )
        keep = options["keep"]
        if keep < 1:
            raise CommandError("--keep must be at least 1.")

        bucket = options["bucket"] or _setting("BACKUP_BUCKET")
        if options["upload"]:
            self._check_upload_settings(bucket)

        target_dir = Path(options["dir"])
        target_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{BACKUP_PREFIX}{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        target = target_dir / filename

        buffer = StringIO()
        call_command(
            "dumpdata",
            stdout=buffer,
            natural_foreign=True,
            natural_primary=True,
            exclude=["contenttypes", "auth.permission"],
        )
        buffer.seek(0)
        target.write_text(buffer.read(), encoding="utf-8", newline="\n")

        if options["upload"]:
            self._upload(target, bucket, keep)
            target.unlink()
            logger.info("Uploaded backup %s to bucket %s", target.name, bucket)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Backup uploaded: s3://{bucket}/{REMOTE_PREFIX}{target.name}"
                )
            )
            return

        backups = sorted(target_dir.glob(f"{BACKUP_PREFIX}*.json"))
        for stale in backups[: max(0, len(backups) - keep)]:
            stale.unlink()
            logger.info("Deleted old backup %s", stale.name)

        logger.info("Wrote backup %s (%.1f KB)", target, target.stat().st_size / 1024)
        self.stdout.write(self.style.SUCCESS(f"Backup written: {target}"))

    def _check_upload_settings(self, bucket):
        if not bucket:
            raise CommandError(
                "--upload needs a bucket: set BACKUP_BUCKET or pass --bucket."
            )
        missing = [
            name
            for name in (
                "AWS_S3_ENDPOINT_URL",
                "AWS_ACCESS_KEY_ID",
                "AWS_SECRET_ACCESS_KEY",
            )
            if not _setting(name)
        ]
        if missing:
            raise CommandError(
                "Missing upload settings: " + ", ".join(missing) + "."
            )

    def _client(self):
        return boto3.client(
            "s3",
            endpoint_url=_setting("AWS_S3_ENDPOINT_URL"),
            region_name=_setting("AWS_S3_REGION_NAME", "auto"),
            aws_access_key_id=_setting("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=_setting("AWS_SECRET_ACCESS_KEY"),
            config=Config(
                request_checksum_calculation="when_required",
                response_checksum_validation="when_required",
            ),
        )

    def _upload(self, target, bucket, keep):
        client = self._client()
        key = f"{REMOTE_PREFIX}{target.name}"
        try:
            client.put_object(
                Bucket=bucket,
                Key=key,
                Body=target.read_bytes(),
                ContentType="application/json",
            )
            response = client.list_objects_v2(Bucket=bucket, Prefix=REMOTE_PREFIX)
            objects = sorted(
                response.get("Contents", []), key=lambda item: item["Key"]
            )
            for stale in objects[: max(0, len(objects) - keep)]:
                client.delete_object(Bucket=bucket, Key=stale["Key"])
                logger.info("Deleted old remote backup %s", stale["Key"])
        except (BotoCoreError, ClientError, OSError) as exc:
            raise CommandError(f"Backup upload failed: {exc}") from exc
