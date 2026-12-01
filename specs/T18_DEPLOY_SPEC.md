# T18 — Production deployment spec (Render Free + Neon + Backblaze B2)

Status: **IN BUILD** (v3, 2026-11-26 — Cloudflare R2 replaced by Backblaze B2,
SMTP replaced by Brevo HTTPS because Render Free blocks outbound SMTP)
Build order: T18 is next, before T20 (profile photos), T21 (public school
pages) and the final UI pass.

---

## 1. Goal

Put the real application on the internet with **no monthly hosting bill, no
card on file**, and keep the data safe:

- managed PostgreSQL on **Neon Free** (not Render Postgres — its free database
  is deleted after 30 days),
- **Render Free** web service (Docker, because WeasyPrint needs Pango),
- HTTPS on `skulmark.onrender.com`,
- uploaded files on **Backblaze B2** (10 GB free, private bucket, no card;
  Render's disk is wiped on every restart),
- nightly database backup to B2 through **GitHub Actions** (Render cron jobs
  are paid, and Free has no shell),
- **Brevo HTTPS API** for email (Render Free blocks SMTP ports 25/465/587),
- Termii SMS behind environment variables (optional cost),
- the 604-test suite still green.

## 2. Approved choices

| # | Decision | Choice | Cost |
|---|---|---|---|
| 1 | SMS | **Termii** | per message (about ₦4–7), optional |
| 2 | Email | **Brevo HTTPS API** (single verified sender, no domain) | free 300/day |
| 3 | File storage | **Backblaze B2** (S3-compatible, private) | free 10 GB, no card |
| 4 | Backups | **B2** + GitHub Actions schedule | free |
| 5 | Public address | **`skulmark.onrender.com`** first | free |
| 6 | Database | **Neon Free** | free, no card |
| 7 | Web server | **Render Free (Docker)** | free, no card |

**Rejected:** Cloudflare R2 — it requires a card or PayPal on file and has no
hard spending cap. Backblaze B2 gives the same S3 API without a card.

## 3. The honest limits of the free stack

1. **Cold start.** Render Free sleeps after **15 minutes** without traffic and
   takes **about one minute** to wake. Acceptable for a pilot.
2. **750 instance hours/month.** A service that never sleeps uses ~730 hours —
   under the limit, but only just. One web service only. Spun-down time does
   not count.
3. **Neon Free** = 100 compute-hours/month and 1 GB storage per project. It
   scales to zero after 5 minutes idle. If the allowance is used, compute is
   suspended until next month; data is not deleted and there is no card to
   charge.
4. **No Render shell, cron jobs, or one-off jobs on Free.** Migrations and
   `createsuperuser` run from the owner's PC against Neon's **direct** URL;
   backups run as a GitHub Actions workflow.
5. **Ephemeral disk.** Every restart/deploy/spin-down wipes the container.
   Database on Neon, files on B2, backups on B2.
6. **SMTP is blocked.** Free web services cannot send on ports 25/465/587.
   Email must use an HTTPS API; Brevo is chosen because it verifies a single
   sender address, so no domain purchase is needed.
7. **SMS is the only real cost.** Termii is pay-as-you-go. If the wallet is
   empty, **T7d already covers it**: the office sets a temporary password for
   users with no email. The pilot can run at ₦0 with `SMS_BACKEND=console`.
8. **Dev data must not go live.** The dev database holds 72 placeholder pupils
   and demo invoices. Production starts empty.
9. **B2 free tier** is 10 GB of storage with no card. Private buckets need no
   payment history. The pilot uses a few hundred MB.

## 4. Code changes (built)

### 4.1 `config/settings/base.py`
- `STATIC_ROOT = BASE_DIR / "staticfiles"`.
- `whitenoise.middleware.WhiteNoiseMiddleware` after `SecurityMiddleware`.
- `STORAGES`: static → WhiteNoise compressed storage; default → local disk
  (production overrides it).
- Safe defaults for `DB_NAME` / `DB_USER` / `DB_PASSWORD`.
- `EMAIL_PROVIDER`, `EMAIL_TIMEOUT`, `BACKUP_BUCKET` from env.

### 4.2 `config/settings/production.py`
- **Neon via `DATABASE_URL`** (`dj-database-url`), using the **pooled** URL.
- `DISABLE_SERVER_SIDE_CURSORS = True`, `CONN_MAX_AGE = 0`.
- **Brevo HTTPS email** (`EMAIL_PROVIDER=brevo` + `BREVO_API_KEY`), with
  `console` as the safe default and `smtp` kept for paid hosts.
- B2 storage (`django-storages[s3]` + `boto3`): bucket, endpoint, keys,
  region, `signature_version=s3v4`, private ACL, signed URLs, no overwrite,
  `AWS_S3_CLIENT_CONFIG` with checksums only when required (B2 rejects some
  boto3 default checksum headers).
- `AXES_IPWARE_PROXY_COUNT = 1` (lockout behind Render's proxy).
- `ADMINS` from `ADMIN_EMAILS` for 500 alerts.
- `SECURE_HSTS_SECONDS = 3600` at first; raised to one year after HTTPS is
  confirmed.

### 4.3 SMS — `apps/accounts/channels.py`
- `SMS_BACKEND` = `console` (default) or `termii` (production).
- Termii POSTs to `https://api.ng.termii.com/api/sms/send` with stdlib
  `urllib.request`, 10 s timeout.
- On failure it raises `SmsDeliveryError`; the view shows a friendly message.
  The code is never logged at INFO in production.

### 4.4 Email — `apps/core/email_backends.py`
- `BrevoEmailBackend` uses `https://api.brevo.com/v3/smtp/email` (port 443).
- Standard library only; supports text, HTML alternative, attachments,
  cc/bcc/reply-to and extra headers.
- HTTP/network failures raise `EmailDeliveryError`; `fail_silently` is
  respected. The API key is never logged.

### 4.5 Backups — `apps/core/management/commands/db_backup.py`
- `--upload` uploads the JSON dump to `backups/` in the bucket, deletes the
  local copy, and keeps the newest `--keep` (7) remote objects.
- Upload settings are checked before the dump is written; a failed upload
  keeps the local file.
- Local-only behaviour is unchanged.

### 4.6 Deployment files
- `Dockerfile` — `python:3.11-slim`, Pango/HarfBuzz/fonts, non-root user,
  Gunicorn on `$PORT`.
- `.dockerignore` — `.venv`, `.git`, `media/`, `backups/`, `__pycache__`,
  `.env`, `staticfiles/`.
- `render.yaml` — Free Docker web service, Frankfurt, start command runs
  `collectstatic` + `migrate` + Gunicorn (no `preDeployCommand`: it is paid).
- `.github/workflows/backup.yml` — daily 01:00 UTC (02:00 Lagos), manual
  dispatch, uses the direct Neon URL and B2 secrets.
- `DEPLOY.md` — Neon, B2, Render, Brevo, Termii, backup and restore runbook.
- `.env.example` — every variable, no real values.

### 4.7 Requirements
- One source of truth: root `requirements.txt` (CI already uses it).
- Added `gunicorn`, `whitenoise`, `dj-database-url`, `django-storages`,
  `boto3` and their pins.
- `pytest`/`pytest-django` stay in the same file (CI installs it).

## 5. Environment variables

| Variable | Example | Where |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.production` | render.yaml |
| `SECRET_KEY` | long random | Render (generate) |
| `DEBUG` | `False` | Render |
| `ALLOWED_HOSTS` | `skulmark.onrender.com` | Render |
| `CSRF_TRUSTED_ORIGINS` | `https://skulmark.onrender.com` | Render |
| `DATABASE_URL` | Neon **pooled** URL | Render |
| `EMAIL_PROVIDER` | `console` → `brevo` | Render |
| `BREVO_API_KEY` | Brevo API key | Render |
| `DEFAULT_FROM_EMAIL` | `Skulmark <verified@…>` | Render |
| `SMS_BACKEND` | `console` → `termii` | Render |
| `TERMII_API_KEY`, `TERMII_SENDER_ID` | secret / `N-Alert` | Render |
| `AWS_STORAGE_BUCKET_NAME` | `skulmark-medias` | Render |
| `AWS_S3_ENDPOINT_URL` | `https://s3.us-east-005.backblazeb2.com` | Render + GitHub |
| `AWS_S3_REGION_NAME` | `us-east-005` | Render + GitHub |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | B2 token | Render + GitHub |
| `BACKUP_BUCKET` | `skulmark-medias` | Render + GitHub |
| `LOG_LEVEL` | `INFO` | Render |
| `SECURE_HSTS_SECONDS` | `3600` → `31536000` | Render |
| `ADMIN_EMAILS` | your email | Render |

GitHub Actions backup secrets: `SECRET_KEY`, `ALLOWED_HOSTS`,
`DATABASE_URL` (**direct**), `AWS_S3_ENDPOINT_URL`, `AWS_S3_REGION_NAME`,
`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `BACKUP_BUCKET`.

## 6. Build steps (in order)

1. Settings (4.1–4.3), email backend, `db_backup --upload` + tests — **done**.
2. Dockerfile, `.dockerignore`, `render.yaml`, `backup.yml`, `DEPLOY.md` —
   **done**.
3. Local production smoke test (`check --deploy`, collectstatic, migrate,
   optional Docker run, render one PDF).
4. Owner creates: Neon project, B2 bucket + key, Render account, GitHub
   secrets, Brevo sender + key, Termii account (optional).
5. First deploy → migrations run at start → create superuser and the real
   school from the PC (no shell on Free).
6. Verification (section 8) → raise HSTS → custom domain when bought.

## 7. Tests added

- `apps/accounts/test_sms.py`: console default; Termii payload correct
  (mocked `urlopen`); HTTP error → `SmsDeliveryError`; no code logged in
  production mode; phone sent as `234…`.
- `apps/core/test_email_backend.py`: payload (text/HTML/attachments), default
  sender, HTTP/network errors, `fail_silently`, no recipients, count.
- `apps/core/test_backup_upload.py`: upload key, local file removed, remote
  rotation keeps newest N, missing bucket/credentials refused, failed upload
  keeps the local file, local-only mode unchanged.
- `apps/core/test_deployment_settings.py`: WhiteNoise/`STATIC_ROOT`, local
  media in dev, Neon pooled DB parsing, B2 storage options, Brevo selection,
  axes proxy setting, HTTPS redirect.

## 8. Acceptance checklist (owner verifies)

- [ ] `https://skulmark.onrender.com` loads over HTTPS (first load may take
      ~1 min after idle — expected on Free)
- [ ] Login works; 5 wrong passwords lock the account; the message shows
- [ ] Brevo password reset email arrives
- [ ] If Termii is funded: SMS reset arrives on a real phone
- [ ] Upload a document → force a redeploy → the document still downloads
      (B2 works)
- [ ] A report-card PDF renders correctly on the server (Pango works)
- [ ] GitHub Actions `backup` run is green and a file appears in B2
      `backups/`
- [ ] Production DB has only real data
- [ ] `check --deploy` on the server shows no errors

## 9. Out of scope

T20 photos, T21 public pages/subdomains, UI restyle, receipt redesign,
analytics, Paystack.

## 10. Risks

| Risk | Mitigation |
|---|---|
| 1-minute cold start annoys users | Explain to the pilot school; upgrade to Starter ($7/mo) later — no code change |
| 750-hour cap | One free service only; spun-down time does not count |
| Neon 100 CU-hours / 1 GB | `CONN_MAX_AGE=0`, pooled URL, no keep-alive pinger |
| WeasyPrint on the server | Docker image mirrors the CI libraries; PDF smoke test before handover |
| Media lost on restart | B2 is the default storage; redeploy check |
| Backup never runs | GitHub Actions failure email; monthly manual `--upload` + restore drill |
| B2 checksum rejection | `AWS_S3_CLIENT_CONFIG` sends checksums only when required |
| Brevo sender not verified | Verify the sender before switching `EMAIL_PROVIDER=brevo`; app fails fast without a key |
| Secrets leaked | `.env` ignored; Render/GitHub secrets only; `.env.example` holds no real values |
