"""T18: db_backup --upload sends dumps to Backblaze B2 and rotates them."""

import json
from io import StringIO

import pytest
from botocore.exceptions import BotoCoreError
from django.core.management import CommandError, call_command

from apps.core.management.commands import db_backup


class _FakeS3:
    def __init__(self, existing=None, fail_put=False):
        self.puts = []
        self.deletes = []
        self.existing = list(existing or [])
        self.fail_put = fail_put

    def put_object(self, **kwargs):
        if self.fail_put:
            raise BotoCoreError()
        self.puts.append(kwargs)
        # The real bucket lists the object we just uploaded.
        self.existing.append({"Key": kwargs["Key"]})

    def list_objects_v2(self, Bucket, Prefix):
        assert Prefix == db_backup.REMOTE_PREFIX
        return {"Contents": list(self.existing)}

    def delete_object(self, Bucket, Key):
        self.deletes.append(Key)


def _configure(settings, **overrides):
    settings.AWS_S3_ENDPOINT_URL = "https://s3.us-east-005.backblazeb2.com"
    settings.AWS_S3_REGION_NAME = "us-east-005"
    settings.AWS_ACCESS_KEY_ID = "key"
    settings.AWS_SECRET_ACCESS_KEY = "secret"
    settings.BACKUP_BUCKET = "skulmark-medias"
    for name, value in overrides.items():
        setattr(settings, name, value)


def _use_fake(monkeypatch, fake):
    monkeypatch.setattr(db_backup.boto3, "client", lambda *args, **kwargs: fake)


@pytest.mark.django_db
def test_upload_sends_the_dump_and_deletes_the_local_copy(
    tmp_path, settings, monkeypatch
):
    _configure(settings)
    fake = _FakeS3()
    _use_fake(monkeypatch, fake)
    out = StringIO()

    call_command(
        "db_backup", dir=str(tmp_path), force=True, upload=True, stdout=out
    )

    assert len(fake.puts) == 1
    put = fake.puts[0]
    assert put["Bucket"] == "skulmark-medias"
    assert put["Key"].startswith("backups/school-saas-backup-")
    assert put["Key"].endswith(".json")
    assert put["ContentType"] == "application/json"
    assert isinstance(json.loads(put["Body"]), list)
    assert list(tmp_path.glob("school-saas-backup-*.json")) == []
    assert "Backup uploaded" in out.getvalue()


@pytest.mark.django_db
def test_remote_rotation_keeps_the_newest_and_deletes_the_oldest(
    tmp_path, settings, monkeypatch
):
    _configure(settings)
    existing = [
        {"Key": f"backups/school-saas-backup-2025010{day}-000000.json"}
        for day in range(1, 9)
    ]
    fake = _FakeS3(existing=existing)
    _use_fake(monkeypatch, fake)

    call_command(
        "db_backup", dir=str(tmp_path), force=True, upload=True, keep=7
    )

    # 8 old objects + the new one = 9; keep 7 means the 2 oldest go.
    assert fake.deletes == [existing[0]["Key"], existing[1]["Key"]]


@pytest.mark.django_db
def test_upload_requires_a_bucket(tmp_path, settings):
    _configure(settings, BACKUP_BUCKET="")
    with pytest.raises(CommandError, match="bucket"):
        call_command("db_backup", dir=str(tmp_path), force=True, upload=True)


@pytest.mark.django_db
def test_upload_requires_storage_credentials(tmp_path, settings):
    _configure(settings, AWS_ACCESS_KEY_ID="")
    with pytest.raises(CommandError, match="AWS_ACCESS_KEY_ID"):
        call_command("db_backup", dir=str(tmp_path), force=True, upload=True)


@pytest.mark.django_db
def test_a_failed_upload_keeps_the_local_file(tmp_path, settings, monkeypatch):
    _configure(settings)
    _use_fake(monkeypatch, _FakeS3(fail_put=True))

    with pytest.raises(CommandError, match="upload failed"):
        call_command("db_backup", dir=str(tmp_path), force=True, upload=True)

    assert len(list(tmp_path.glob("school-saas-backup-*.json"))) == 1


@pytest.mark.django_db
def test_local_only_mode_still_writes_a_file(tmp_path, settings):
    call_command("db_backup", dir=str(tmp_path), force=True)
    assert len(list(tmp_path.glob("school-saas-backup-*.json"))) == 1
