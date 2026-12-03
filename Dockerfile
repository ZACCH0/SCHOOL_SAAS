FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_SETTINGS_MODULE=config.settings.production

# WeasyPrint (report-card PDFs) needs Pango, Cairo and fonts.
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpango-1.0-0 \
        libpangocairo-1.0-0 \
        libgdk-pixbuf-2.0-0 \
        libharfbuzz0b \
        fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Render sends traffic to $PORT (default 10000). start.sh runs collectstatic
# and migrate before Gunicorn; it must be called as ONE command because
# Render's Docker Command field is not run through a shell (no "&&").
EXPOSE 10000

RUN addgroup --gid 10001 app \
    && adduser --uid 10001 --gid 10001 --disabled-password --gecos "" app \
    && mkdir -p /app/staticfiles \
    && chown -R app:app /app
USER app

CMD ["sh", "/app/start.sh"]
