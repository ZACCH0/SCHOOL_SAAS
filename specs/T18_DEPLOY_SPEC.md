# T18 — Production deployment spec (Render + R2 + Termii + Resend)

Status: **AWAITING OWNER APPROVAL** (written 2026-11-26)
Build order: T18 is next, before T20 (profile photos), T21 (public school pages) and the final UI pass.

---

## 1. Goal

Put the real application on the internet, on a server that survives restarts, with:

- a managed PostgreSQL database,
- HTTPS on a real hostname,
- static files served by the app process (no separate CDN needed),
- uploaded files (documents now, photos in T20) stored off the server so a deploy cannot delete them,
- real SMS (Termii) for one-time codes,
- real email (Resend) for password resets,
- a nightly database backup stored off the server,
- the existing 604-test suite still green.

## 2. Decisions approved by the owner (2026-11-26)

| # | Decision | Choice |
|---|---|---|
| 1 | SMS provider | **Termii** (Nigerian, naira billing) |
| 2 | Email provider | **Resend** (SMTP, free tier 3,000/month) |
| 3 | File storage | **Cloudflare R2** (S3-compatible, free tier, no egress fee) |
| 4 | Backup target | **Same R2 bucket**, separate `backups/` prefix |
| 5 | Public address | **Render URL first** (`skulmark.onrender.com`); custom domain later |

## 3. Hard facts the owner must accept

1. **WeasyPrint needs system libraries (pango/harfbuzz).** Render's native Python
   runtime cannot `apt-get install` them. The web service will therefore run from a
   small **Dockerfile** (`python:3.11-slim` + the same libs our GitHub Actions job
   installs). This is packaging, not a new application technology.
2. **Render's free PostgreSQL is deleted after 30 days.** A school pilot cannot use it.
   Paid Postgres is required (Basic-256mb, about **$6/month**).
3. **Render's free web service sleeps after 15 minutes of inactivity** (first request
   then takes ~30–50 s). For a school using it daily, the Starter plan
   (about **$7/month**) is the realistic minimum. Total running cost about
   **$13–15/month**.
4. **Resend needs a verified domain** to send to arbitrary addresses. Until
   `skulmark.com` is bought and verified, only the account owner's own email can
   receive mail. **Buy the domain now** (about $10/year) even though the app stays on
   the Render URL; the domain is used for email and for the custom domain later.
5. **The dev data must NOT go live.** The dev database holds 72 placeholder pupils,
   demo invoices and test accounts. Production starts **empty**: migrate, create the
   superuser, create the real school, enter real data.
6. **Termii sender ID**: a custom sender ID (`Skulmark`) needs Termii approval.
   Until approved, use the shared `N-Alert` sender. SMS is billed per message.

## 4. What changes in the code

### 4.1 Settings — `config/settings/base.py`
- `STATIC_ROOT = BASE_DIR / "staticfiles"` (WhiteNoise needs a collect target).
- Add `whitenoise.middleware.WhiteNoiseMiddleware` directly after
  `SecurityMiddleware`.
- Add a `STORAGES` block:
  - `staticfiles` → `whitenoise.storage.CompressedStaticFilesStorage`
  - `default` → local filesystem in base; overridden in production.
- Give `DB_*` settings safe defaults so build-time commands (e.g. `collectstatic`)
  can run without a database: `DB_NAME`/`DB_USER`/`DB_PASSWORD` default to
  `school_saas` (dev/CI already set the real values).

### 4.2 Settings — `config/settings/production.py`
- **Database from `DATABASE_URL`** (Render provides one URL). Add
  `dj-database-url` and use `DATABASE_URL` when present; keep the separate
  `DB_*` values as a fallback for a manual server.
- `CONN_MAX_AGE = 600` (reuse DB connections).
- **Email**: SMTP to Resend, all from env:
  `EMAIL_HOST=smtp.resend.com`, `EMAIL_PORT=587`, `EMAIL_USE_TLS=True`,
  `EMAIL_HOST_USER=resend`, `EMAIL_HOST_PASSWORD=<RESEND_API_KEY>`,
  `DEFAULT_FROM_EMAIL=Skulmark <no-reply@skulmark.com>`.
- **Storage**: R2 via `django-storages[s3]` + `boto3`
  (`AWS_STORAGE_BUCKET_NAME`, `AWS_S3_ENDPOINT_URL`,
  `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_REGION_NAME=auto`,
  `AWS_DEFAULT_ACL=None`, `AWS_QUERYSTRING_AUTH=True`, `AWS_S3_FILE_OVERWRITE=False`).
- **Proxy awareness for django-axes** (fixes the known issue at line 667):
  `AXES_IPWARE_PROXY_COUNT = 1` and `AXES_IPWARE_META_PRECEDENCE_ORDER`.
- `SECURE_HSTS_SECONDS` stays **3600** for the first deploy; raised to
  **31536000** only after HTTPS is confirmed working.

### 4.3 SMS — `apps/accounts/channels.py`
- New setting `SMS_BACKEND` = `console` (dev/test, current behaviour) or `termii`
  (production).
- Termii sender: `POST https://api.ng.termii.com/api/sms/send` with
  `{"to": "+234…", "from": "<sender>", "sms": "...", "type": "plain", "channel": "generic", "api_key": "..."}`.
- Use the Python standard library (`urllib.request`, 10 s timeout) — no new HTTP
  package.
- On HTTP error or network failure: log the failure and raise a
  `SmsDeliveryError`; the reset view shows a friendly "could not send, try again"
  message instead of a 500. Never log the code at INFO in production.
- Phone numbers are already normalised to `+234…` by `apps/accounts/normalization.py`.

### 4.4 Backups — `apps/core/management/commands/db_backup.py`
- New `--upload` flag (or `BACKUP_UPLOAD=True`): after writing the local JSON dump,
  upload it to `R2:<bucket>/backups/`, then delete the local copy.
- Remote rotation: keep the newest `--keep` (default 7) objects in that prefix.
- Local-only behaviour stays the default so the existing 7 tests keep passing.
- A new Render **cron job** runs it daily at 02:00 Africa/Lagos.

### 4.5 Deployment files (new)
- `Dockerfile` — python:3.11-slim, apt pango libs, pip install, copy code.
- `.dockerignore` — `.venv`, `.git`, `media/`, `backups/`, `__pycache__`, `.env`.
- `render.yaml` — blueprint:
  - `databases:` one Postgres (`skulmark-db`),
  - `services:` web (runtime docker) with env vars and
    `preDeployCommand: python manage.py migrate --noinput`,
  - `cronJobs:` one nightly backup job.
- `DEPLOY.md` — the exact click-by-click Render setup, env var table, first-deploy
  checklist, and how to restore a backup.

### 4.6 Requirements
- Keep **one** source of truth: root `requirements.txt` (CI already uses it).
- Add: `gunicorn`, `whitenoise`, `dj-database-url`, `django-storages[s3]`,
  `boto3`.
- Remove `pytest`, `pytest-django`, `pluggy`, `iniconfig` from the production file?
  **Decision needed** — CI installs this same file, so they must stay. Option:
  keep them (harmless, ~2 MB) and note it as accepted debt. Recommended: keep,
  simpler and CI stays green.
- The old `requirements/base.txt` and `requirements/dev.txt` are stale and drift
  from the root file. **Decision needed**: delete the folder (recommended) or keep
  it with a "do not use" note.

### 4.7 `config/urls.py`
- No change expected. (If Render's health check needs a public 200, we confirm `/`
  or add `/healthz/` returning `{"ok": true}` with no DB access — only if needed.)

## 5. Environment variables (production)

| Variable | Example | Notes |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.production` | set in render.yaml |
| `SECRET_KEY` | long random | Render generate |
| `DEBUG` | `False` | |
| `ALLOWED_HOSTS` | `skulmark.onrender.com,skulmark.com,www.skulmark.com` | add domain later |
| `CSRF_TRUSTED_ORIGINS` | `https://skulmark.onrender.com` | add domain later |
| `DATABASE_URL` | from Render Postgres | |
| `SMS_BACKEND` | `termii` | |
| `TERMII_API_KEY` | secret | |
| `TERMII_SENDER_ID` | `N-Alert` then `Skulmark` | |
| `RESEND_API_KEY` | secret | |
| `DEFAULT_FROM_EMAIL` | `Skulmark <no-reply@skulmark.com>` | after domain verify |
| `AWS_STORAGE_BUCKET_NAME` | `skulmark-media` | R2 |
| `AWS_S3_ENDPOINT_URL` | `https://<accountid>.r2.cloudflarestorage.com` | |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | R2 token | |
| `BACKUP_BUCKET` | `skulmark-backups` | may be the same bucket |
| `LOG_LEVEL` | `INFO` | |
| `SECURE_HSTS_SECONDS` | `3600` | raise later |

`.env.example` will be rewritten to match this table.

## 6. Build steps (in order)

1. Settings changes (4.1–4.3), run `python manage.py check` + full `pytest`.
2. `db_backup --upload` + tests.
3. Dockerfile, `.dockerignore`, `render.yaml`, `DEPLOY.md`.
4. Local smoke test of the production settings with a local env file
   (`DEBUG=False`, `check --deploy`), then `docker build` and run the image
   locally against the dev Postgres to prove WeasyPrint PDFs still render.
5. Owner creates the Render account, R2 bucket, Termii and Resend accounts.
6. First deploy: migrate → `createsuperuser` → create the real school in `/admin/`.
7. Verification (section 8).
8. Raise HSTS, set the custom domain when bought.

## 7. Tests to add

- `apps/accounts/test_sms.py`: console backend in dev; Termii payload is correct
  (mocked `urlopen`); HTTP error raises `SmsDeliveryError`; no code logged in
  production mode; phone is sent in `+234…` form.
- `apps/core/test_backup_upload.py`: upload called with the right key; local file
  removed after upload; remote rotation keeps the newest N; local-only mode
  unchanged.
- `config/settings` test: production settings parse `DATABASE_URL`; `SMS_BACKEND`
  defaults to console; `STATIC_ROOT` is set; WhiteNoise is in `MIDDLEWARE`.
- CI: add a `python manage.py check --deploy` step with production-like env values
  (must report no errors; W005/W021 stay until the domain exists).

## 8. Acceptance checklist (owner verifies)

- [ ] `https://skulmark.onrender.com` loads over HTTPS with a valid certificate
- [ ] Login works; wrong password 5 times locks out; the lockout message shows
- [ ] A password reset by **email** arrives in a real inbox
- [ ] A password reset by **SMS** arrives on a real Nigerian phone; Termii dashboard
      shows the message and its cost
- [ ] Upload a document, then **redeploy** — the document still downloads
- [ ] Print/open a report-card PDF — fonts and layout correct on the server
- [ ] `python manage.py db_backup --upload` from the Render shell puts a file in R2
- [ ] The cron job ran overnight and R2 shows a new backup
- [ ] Production database contains only real data (no placeholder pupils)
- [ ] `python manage.py check --deploy` on the server: no errors

## 9. Out of scope for T18

- Profile photos (T20), public school pages/subdomains (T21), UI restyle, receipt
  redesign, analytics.
- Cloudflare DNS/subdomain automation for T21 (the custom domain is only pointed at
  Render in this task).
- Payment gateway (Paystack) — still later.

## 10. Risks

| Risk | Mitigation |
|---|---|
| WeasyPrint fails on the server | Docker image mirrors the CI libraries; smoke-tested before deploy |
| Media lost on deploy | R2 is the default storage; verified by the redeploy check |
| Backups only on the server | Upload to R2 + remote rotation + monthly restore drill |
| SMS cost runaway | Existing rate limit (5 codes/user/hour) + Termii balance alert |
| Email blocked as spam | Verify the domain (SPF/DKIM in Resend) before real use |
| Free tier sleeping / DB expiry | Paid Starter + Basic Postgres (~$13–15/month) |
| Secrets leaked | `.env` git-ignored; Render env vars only; `.env.example` has no real values |
