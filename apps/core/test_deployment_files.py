"""T18: the deploy wiring must stay runnable.

Render's Docker Command field is executed as command + arguments, not through
a shell, so a start line written as "collectstatic && migrate && gunicorn"
fails in production with `unrecognized arguments: && ...`. The real sequence
lives in start.sh and every file that references it is checked here.
"""

from pathlib import Path

from django.conf import settings

ROOT = Path(settings.BASE_DIR)


def test_start_script_exists_with_lf_endings():
    script = ROOT / "start.sh"
    assert script.is_file(), "start.sh is the container entrypoint"

    raw = script.read_bytes()
    assert b"\r\n" not in raw, "CRLF would break sh inside the Linux container"

    text = raw.decode("utf-8")
    assert "set -e" in text, "a failed collectstatic/migrate must stop the boot"
    assert "collectstatic --noinput" in text
    assert "migrate --noinput" in text
    assert "exec gunicorn config.wsgi:application" in text, "exec keeps PID 1 signals"
    assert "${PORT:-10000}" in text, "Render supplies PORT; 10000 is the local default"


def test_dockerfile_runs_the_start_script_as_one_command():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert 'CMD ["sh", "/app/start.sh"]' in dockerfile
    assert "&&" not in dockerfile.split("CMD ")[-1], "CMD must not rely on a shell"


def test_render_blueprint_calls_the_script_without_shell_operators():
    blueprint = (ROOT / "render.yaml").read_text(encoding="utf-8")
    command_lines = [
        line.strip()
        for line in blueprint.splitlines()
        if line.strip().startswith("dockerCommand:")
    ]
    assert command_lines == ["dockerCommand: sh /app/start.sh"], (
        "Render does not run this field through a shell; call the script instead"
    )
    assert "gunicorn" not in "\n".join(command_lines)


def test_gitattributes_keeps_shell_scripts_as_lf():
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "*.sh text eol=lf" in attributes


# --- Nightly backup workflow ------------------------------------------------
# Six scheduled runs (2026-12-02 .. 2026-12-08) failed at "Dump and upload the
# database" and the log said nothing useful, because the command's own guard
# raised the error. A preflight step now reports the shape of each secret so a
# failed run names the culprit.

BACKUP_WORKFLOW = ROOT / ".github" / "workflows" / "backup.yml"

BACKUP_SECRETS = [
    "SECRET_KEY",
    "ALLOWED_HOSTS",
    "DATABASE_URL",
    "AWS_S3_ENDPOINT_URL",
    "AWS_S3_REGION_NAME",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "BACKUP_BUCKET",
]


def _backup_workflow():
    assert BACKUP_WORKFLOW.is_file(), "the nightly backup workflow must exist"
    return BACKUP_WORKFLOW.read_text(encoding="utf-8")


def test_backup_checks_secrets_before_running_the_backup():
    text = _backup_workflow()
    preflight = "Check the secrets are shaped correctly"
    assert preflight in text, "a failed backup must explain which secret is wrong"
    assert text.index(preflight) < text.index("db_backup --upload"), (
        "the check has to run before the backup so its message is the failure"
    )


def test_backup_preflight_covers_every_secret_the_workflow_uses():
    text = _backup_workflow()
    for name in BACKUP_SECRETS:
        assert f'check {name} "$' in text, f"{name} is not checked"


def test_backup_preflight_rejects_the_pooled_database_url():
    text = _backup_workflow()
    assert "-pooler" in text
    assert "the backup needs the DIRECT Neon URL" in text, (
        "PgBouncer cannot serve the dump, and the hint must say so"
    )
    assert "must start with postgresql://" in text, "a schemeless URL never parses"


def test_backup_preflight_catches_a_whole_env_line_pasted_as_the_value():
    text = _backup_workflow()
    assert "${value#" in text, "a value like 'NAME=abc' must be refused"
    assert "paste only the value" in text


def test_backup_workflow_never_prints_a_secret_value():
    for line in _backup_workflow().splitlines():
        if "echo" not in line:
            continue
        for name in BACKUP_SECRETS:
            assert f'"${name}"' not in line, f"{line.strip()} prints {name}"
            assert f"${name}" not in line.replace(f'"${name}"', ""), (
                f"{line.strip()} references {name} in an echo"
            )


def test_backup_workflow_reads_secrets_only_through_env():
    """Values belong in `env:`; an inline ${{ secrets.X }} in a run block can
    end up printed by a failing command."""
    lines = _backup_workflow().splitlines()
    assert sum("${{ secrets." in line for line in lines) == len(BACKUP_SECRETS)
    for line in lines:
        if "${{ secrets." in line:
            assert line.strip().endswith("}}"), line
            assert not line.strip().startswith(("- ", "run:")), line
