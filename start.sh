#!/bin/sh
# Container start for Render (T18).
#
# Render's "Docker Command" field is executed as command + arguments, NOT
# through a shell, so "a && b && c" there is passed to "a" as extra
# arguments. The sequence therefore lives here and is called as one command:
#     sh /app/start.sh
set -e

python manage.py collectstatic --noinput
python manage.py migrate --noinput

# exec so Gunicorn becomes PID 1 and receives Render's stop/restart signals.
exec gunicorn config.wsgi:application \
    --bind "0.0.0.0:${PORT:-10000}" \
    --workers 2 \
    --threads 2 \
    --timeout 60
