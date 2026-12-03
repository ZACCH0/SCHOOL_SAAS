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
