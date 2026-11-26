# T18 — Production deployment spec (Render Free + Neon + R2)

Status: **AWAITING OWNER APPROVAL** (v2, 2026-11-26 — switched to Neon + Render Free at the owner's request)
Build order: T18 is next, before T20 (profile photos), T21 (public school pages) and the final UI pass.

---

## 1. Goal

Put the real application on the internet with **no monthly hosting bill**, and keep the
data safe:

- managed PostgreSQL on **Neon Free** (not Render Postgres — Render's free database is
  deleted after 30 days),
- **Render Free** web service (Docker, because WeasyPrint needs pango),
- HTTPS on `skulmark.onrender.com`,
- uploaded files on **Cloudflare R2 Free** (Render's disk is wiped on every restart),
- nightly database backup to R2 through **GitHub Actions** (Render cron jobs are paid),
- Termii SMS and Resend email behind environment variables,
- the 604-test suite still green.

## 2. Approved choices

| # | Decision | Choice | Cost |
|---|---|---|---|
| 1 | SMS | **Termii** | per message (about ₦4–7) |
| 2 | Email | **Resend** (SMTP; any SMTP provider works through env) | free 3,000/month |
| 3 | File storage | **Cloudflare R2** | free 10 GB |
| 4 | Backups | **R2** + GitHub Actions schedule | free |
| 5 | Public address | **`skulmark.onrender.com`** first | free |
| 6 | Database | **Neon Free** | free |
| 7 | Web server | **Render Free (Docker)** | free |

## 3. The honest limits of the free stack

These are real, documented limits — not guesses:

1. **Cold start.** A Render Free web service sleeps after **15 minutes** with no traffic
   and takes **about one minute** to wake up. The first teacher/parent of the morning
   waits ~1 minute; after that it is fast. Acceptable for a pilot, not for a paying
   school that expects instant loading at 7 a.m.
2. **750 instance hours/month.** A service that never sleeps uses ~730 hours — under the
   limit, but only just. One web service only. If the limit is passed, Render suspends
   free services until the next month.
3. **Neon Free** = 100 compute-hours/month and 1 GB storage per project. It also scales
   to zero when idle (a short extra delay on the first query). Fine for one school.
4. **No Render cron jobs on Free.** The nightly backup runs as a **GitHub Actions
   scheduled workflow** that connects to Neon directly and uploads to R2. Free for a
   public repo; ~60 minutes/month on a private repo (2,000 free).
5. **Ephemeral disk.** Every restart/deploy/spin-down wipes the container. Therefore:
   database on Neon, files on R2, backups on R2. Nothing important on the server disk.
6. **SMS is the only real cost.** There is no free SMS in Nigeria. Termii is
   pay-as-you-go (~₦4–7 per code). If the wallet is empty, **T7d already covers it**:
   the office can set a temporary password for a user with no email. So the pilot can
   run at ₦0 by keeping `SMS_BACKEND=console` until the school funds Termii.
7. **Email needs a verified sender.** Resend requires a verified domain. Without buying
   `skulmark.com`, only the account owner's own address can receive mail. The code uses
   plain SMTP env vars, so we can point at **Brevo Free** (verify a single sender email,
   no domain needed, 300/day) for the launch and switch to Resend after the domain is
   bought — **no code change**.
8. **Dev data must not go live.** The dev database holds 72 placeholder pupils and demo
   invoices. Production starts empty.
9. **Render may throttle a free service that makes heavy outbound calls** (Neon, R2,
   Termii, Resend). At pilot volume this is not a concern, but it is a documented
   behaviour.

## 4. Code changes

### 4.1 `config/settings/base.py`
- `STATIC_ROOT = BASE_DIR / "staticfiles"`.
- `whitenoise.middleware.WhiteNoiseMiddleware` right after `SecurityMiddleware`.
- `STORAGES`: `staticfiles` → `whitenoise.storage.CompressedStaticFilesStorage`;
  `default` → local filesystem (production overrides it).
- Safe defaults for `DB_NAME` / `DB_USER` / `DB_PASSWORD` so build-time commands do not
  need a database.

### 4.2 `config/settings/production.py`
- **Neon via `DATABASE_URL`** (`dj-database-url`), using the **pooled** connection string
  (host contains `-pooler`).
- `DISABLE_SERVER_SIDE_CURSORS = True` (required with Neon's PgBouncer pooler).
- `CONN_MAX_AGE = 0` (do not hold Neon compute awake between requests).
- SMTP email from env (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`,
  `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`) — provider-agnostic.
- R2 storage (`django-storages[s3]` + `boto3`): bucket, endpoint, keys, region `auto`,
  no public ACL, signed URLs, no overwrite.
- `AXES_IPWARE_PROXY_COUNT = 1` (fixes the known lockout-behind-proxy issue).
- `SECURE_HSTS_SECONDS = 3600` at first; raised to one year after HTTPS is confirmed.

### 4.3 SMS — `apps/accounts/channels.py`
- `SMS_BACKEND` = `console` (default, dev/test) or `termii` (production).
- Termii: `POST https://api.ng.termii.com/api/sms/send` with
  `{"to": "+234…", "from": "<sender>", "sms": "...", "type": "plain", "channel": "generic", "api_key": "..."}`,
  stdlib `urllib.request`, 10 s timeout — no new HTTP package.
- On failure: log and raise `SmsDeliveryError`; the view shows a friendly message
  instead of a 500. The code itself is never logged at INFO in production.

### 4.4 Backups — `apps/core/management/commands/db_backup.py`
- New `--upload` flag: after writing the JSON dump, upload to `R2:<bucket>/backups/`,
  delete the local copy, and keep the newest `--keep` (7) remote objects.
- Local-only behaviour unchanged (the existing 7 tests keep passing).
- New `.github/workflows/backup.yml`: daily `cron` at 02:00 Africa/Lagos, runs
  `python manage.py db_backup --upload` with Neon + R2 values from GitHub Secrets.
  (Actions cron is UTC — 01:00 UTC = 02:00 Lagos.)

### 4.5 New deployment files
- `Dockerfile` — `python:3.11-slim`, apt pango/harfbuzz libs, pip install, copy code.
- `.dockerignore` — `.venv`, `.git`, `media/`, `backups/`, `__pycache__`, `.env`.
- `render.yaml` — free Docker web service; start command runs
  `python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`.
  Migrations at start (not pre-deploy) because `preDeployCommand` is a paid feature.
  One instance only, so there is no migration race.
- `DEPLOY.md` — Neon setup, R2 bucket + token, Render service, env var table, first
  deploy, backup test, restore drill.

### 4.6 Requirements
- One source of truth: root `requirements.txt` (CI already uses it).
- Add `gunicorn`, `whitenoise`, `dj-database-url`, `django-storages[s3]`, `boto3`.
- Keep `pytest`/`pytest-django` in the same file (CI installs it) — accepted debt.

## 5. Environment variables

| Variable | Example | Where |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.production` | render.yaml |
| `SECRET_KEY` | long random | Render (generate) |
| `DEBUG` | `False` | Render |
| `ALLOWED_HOSTS` | `skulmark.onrender.com,skulmark.com,www.skulmark.com` | Render |
| `CSRF_TRUSTED_ORIGINS` | `https://skulmark.onrender.com` | Render |
| `DATABASE_URL` | Neon **pooled** URL (`...-pooler...`) | Render + GitHub Secrets |
| `SMS_BACKEND` | `console` or `termii` | Render |
| `TERMII_API_KEY`, `TERMII_SENDER_ID` | secret / `N-Alert` | Render |
| `EMAIL_HOST` etc. | Resend or Brevo SMTP | Render |
| `DEFAULT_FROM_EMAIL` | `Skulmark <no-reply@…>` | Render |
| `AWS_STORAGE_BUCKET_NAME` | `skulmark-media` | Render + GitHub Secrets |
| `AWS_S3_ENDPOINT_URL` | `https://<accountid>.r2.cloudflarestorage.com` | both |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | R2 token | both (secrets) |
| `BACKUP_BUCKET` | `skulmark-backups` | GitHub Secrets |
| `LOG_LEVEL` | `INFO` | Render |
| `SECURE_HSTS_SECONDS` | `3600` → `31536000` | Render |

`.env.example` will be rewritten to match.

## 6. Build steps (in order)

1. Settings (4.1–4.3) + full `pytest`.
2. `db_backup --upload` + tests.
3. Dockerfile, `.dockerignore`, `render.yaml`, `backup.yml`, `DEPLOY.md`.
4. Local production smoke test (`DEBUG=False`, `check --deploy`, local Docker run
   against the dev DB, render one PDF).
5. Owner creates: Neon project, R2 bucket + API token, Render account, GitHub secrets,
   Termii account (optional at first).
6. First deploy → migrations run at start → create superuser → create the real school.
7. Verification (section 8) → raise HSTS → custom domain when bought.

## 7. Tests to add

- `apps/accounts/test_sms.py`: console default; Termii payload correct (mocked
  `urlopen`); HTTP error → `SmsDeliveryError`; no code logged in production mode;
  phone sent as `+234…`.
- `apps/core/test_backup_upload.py`: upload key, local file removed, remote rotation
  keeps newest N, local-only mode unchanged.
- Settings test: `DATABASE_URL` parsed (including the pooled host), `STATIC_ROOT` set,
  WhiteNoise in middleware, `SMS_BACKEND` defaults to console.
- CI: add `python manage.py check --deploy` with production-like env (W005/W021 stay
  until the domain exists).

## 8. Acceptance checklist (owner verifies)

- [ ] `https://skulmark.onrender.com` loads over HTTPS (first load may take ~1 min
      after idle — that is expected on Free)
- [ ] Login works; 5 wrong passwords lock the account; the message shows
- [ ] Email password reset arrives (Brevo single-sender or Resend with domain)
- [ ] If Termii is funded: SMS reset arrives on a real phone and appears in the Termii
      dashboard
- [ ] Upload a document → force a redeploy → the document still downloads (R2 works)
- [ ] A report-card PDF renders correctly on the server (pango works in Docker)
- [ ] GitHub Actions `backup` run is green and a file appears in R2 `backups/`
- [ ] Production DB has only real data
- [ ] `check --deploy` on the server shows no errors

## 9. Out of scope

T20 photos, T21 public pages/subdomains, UI restyle, receipt redesign, analytics,
Paystack.

## 10. Risks

| Risk | Mitigation |
|---|---|
| 1-minute cold start annoys users | Explain to the pilot school; upgrade to Starter ($7/mo) later — no code change |
| 750-hour cap | One free service only; spun-down time does not count |
| Neon 100 CU-hours / 1 GB | `CONN_MAX_AGE=0`, pooled URL, no heavy reports; monitor the Neon dashboard |
| WeasyPrint on the server | Docker image mirrors the CI libraries; PDF smoke test before handover |
| Media lost on restart | R2 is the default storage; redeploy check |
| Backup never runs | GitHub Actions failure email; monthly manual `--upload` + restore drill |
| Free service throttled for outbound calls | Pilot volume is low; upgrade path exists |
| Secrets leaked | `.env` ignored; Render/GitHub secrets only; `.env.example` holds no real values |
