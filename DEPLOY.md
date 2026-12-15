# Skulmark deployment runbook (T18)

Target: **Render Free web service + Neon Free PostgreSQL + Backblaze B2 +
GitHub Actions backups**. No monthly bill and **no card on file** at any
provider. The only optional cost is Termii SMS.

```
Browser ──HTTPS──> Render Free (Docker, Frankfurt)
                       │
                       ├── Neon Free PostgreSQL (Frankfurt, pooled)
                       ├── Backblaze B2 (private bucket, signed URLs)
                       ├── Brevo HTTPS API (email)
                       └── Termii HTTPS API (SMS, optional)
GitHub Actions (daily; cron 01:00 UTC, often delayed) ──> Neon direct URL ──> B2 backups/
```

## 0. Why these providers

| Need | Provider | Free allowance | Card? |
|---|---|---|---|
| Web server | Render Free (Docker) | 750 instance hours/month, 512 MB | No |
| Database | Neon Free | 100 CU-hours + 1 GB per project | No |
| Files | Backblaze B2 | 10 GB, private buckets | No |
| Backups | GitHub Actions + B2 | 2,000 min/month (private repo) | No |
| Email | Brevo HTTPS API | 300/day, one verified sender | No |
| SMS | Termii | Pay per message (~₦4–7) | Optional |

**Cloudflare R2 is deliberately not used**: it requires a card on file and has
no hard spending cap. B2 gives 10 GB with no card.

### Known limits (not guesses)

- Render Free sleeps after **15 idle minutes**; the first request takes about
  **1 minute** to wake. After that it is fast.
- Render Free has **no shell, no cron jobs, no persistent disk**. That is why
  migrations/superuser run from your PC, files live in B2, and backups run on
  GitHub Actions.
- Render Free **blocks outbound SMTP** (ports 25/465/587). Email uses Brevo's
  HTTPS API instead.
- Neon scales to zero after 5 idle minutes (a short delay on the first query)
  and **suspends compute** if the monthly 100 CU-hours are used. It does not
  delete data and cannot bill you.
- Do **not** add a keep-alive pinger: it would burn Render's 750 hours and
  Neon's 100 CU-hours (0.25 CU × 730 h ≈ 182 CU-hours → suspended).

## 1. Neon (database)

1. Sign up at <https://neon.com> (GitHub/Google, no card).
2. Create project `skulmark`, region **AWS eu-central-1 (Frankfurt)**.
3. **Connect** → copy two strings:
   - **Pooled** (host contains `-pooler`) → Render `DATABASE_URL`.
   - **Direct** (no `-pooler`) → migrations, `createsuperuser`, GitHub backup.
4. Keep the password safe. If lost, reset the role password in Neon.

## 2. Backblaze B2 (file storage)

1. Sign up at <https://www.backblaze.com/sign-up/cloud-storage> (no card).
2. **Buckets → Create a Bucket**:
   - Name: `skulmark-medias`
   - Files: **Private**
   - Encryption: enabled
   - Object Lock: disabled
   - Region: EU Central (Amsterdam) if available; the pilot bucket is
     `us-east-005`.
3. Note the **Endpoint** and **Region** from the bucket page.
4. **App Keys → Add a New Application Key**:
   - Name: `skulmark-render`
   - Access: `skulmark-medias`
   - Type: **Read and Write**
5. Copy the **keyID** and **applicationKey** once. They are secrets.

Current pilot values (not secret): bucket `skulmark-medias`, endpoint
`https://s3.us-east-005.backblazeb2.com`, region `us-east-005`.

## 3. Render (web service)

1. Sign up at <https://render.com> with GitHub (no card).
2. **New → Web Service** → connect the `SCHOOL_SAAS` repo.
3. Settings:

| Field | Value |
|---|---|
| Name | `skulmark` (the URL becomes `https://skulmark.onrender.com`) |
| Region | **Frankfurt** |
| Branch | `main` |
| Runtime | **Docker** |
| Dockerfile path | `./Dockerfile` |
| Plan | **Free** |
| Auto-Deploy | **On commit** |

> The service name must be globally unique. If `skulmark` is taken, use
> another name and put that exact host in `ALLOWED_HOSTS` and
> `CSRF_TRUSTED_ORIGINS`.

4. Docker Command — **one command, no `&&`**:

```
sh /app/start.sh
```

> Render does not run this field through a shell. `collectstatic && migrate &&
> gunicorn` fails with `unrecognized arguments: && ...` because the rest of the
> line is passed to `collectstatic` as arguments. The sequence lives in
> `start.sh` (collectstatic → migrate → Gunicorn via `exec`).

5. Environment variables:

| Key | Value | Secret |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.production` | no |
| `SECRET_KEY` | click **Generate**; never change it later | yes |
| `DEBUG` | `False` | no |
| `ALLOWED_HOSTS` | `skulmark.onrender.com` | no |
| `CSRF_TRUSTED_ORIGINS` | `https://skulmark.onrender.com` | no |
| `DATABASE_URL` | Neon **pooled** URL | yes |
| `EMAIL_PROVIDER` | `console` first, then `brevo` | no |
| `BREVO_API_KEY` | Brevo API key | yes |
| `DEFAULT_FROM_EMAIL` | `Skulmark <verified-sender@…>` | no |
| `SMS_BACKEND` | `console` first, then `termii` | no |
| `TERMII_API_KEY` | only when funded | yes |
| `TERMII_SENDER_ID` | only when approved | no |
| `AWS_STORAGE_BUCKET_NAME` | `skulmark-medias` | no |
| `AWS_S3_ENDPOINT_URL` | `https://s3.us-east-005.backblazeb2.com` | no |
| `AWS_S3_REGION_NAME` | `us-east-005` | no |
| `AWS_ACCESS_KEY_ID` | B2 keyID | yes |
| `AWS_SECRET_ACCESS_KEY` | B2 applicationKey | yes |
| `BACKUP_BUCKET` | `skulmark-medias` | no |
| `LOG_LEVEL` | `INFO` | no |
| `SECURE_HSTS_SECONDS` | `3600` | no |
| `ADMIN_EMAILS` | your email for 500 alerts | no |

Do **not** set `PORT`; Render provides it.

6. **Create Web Service** and watch the logs. The first build installs
   Pango and the Python packages, then runs `collectstatic`, `migrate` and
   Gunicorn.

## 4. First database setup (no shell on Free)

> **Already done for Five Star (2026-12-04).** Neon holds the school, the
> memberships, the session/period and the pilot data, so there is nothing to
> create here — log in as `zacch_owner` with your existing password. Do this
> section only for a **new** school or after a full reset.

Run these from your PC against Neon's **direct** URL. Use PowerShell in the
project folder with the venv active:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.production"
$env:SECRET_KEY = "the-same-value-as-render"
$env:ALLOWED_HOSTS = "skulmark.onrender.com"
$env:CSRF_TRUSTED_ORIGINS = "https://skulmark.onrender.com"
$env:DATABASE_URL = "postgresql://...@ep-xxxx.aws.neon.tech/neondb?sslmode=require"  # DIRECT, no -pooler

python manage.py migrate
python manage.py createsuperuser
```

These `$env:` values last only for that terminal window.

Then in the browser:

1. Open `https://skulmark.onrender.com/admin/` and log in.
2. Create the real **School**.
3. Create a **Membership**: your user + school + role **OWNER**.
4. Create the **AcademicSession** and **AcademicPeriod**, and mark the
   current ones.
5. Log in at the normal URL. The dashboard should open with real (empty)
   data.

**Never copy the dev database.** The 72 demo pupils and demo invoices must
not go live.

## 5. Brevo email (HTTPS, free)

Render Free cannot use SMTP, so the app uses Brevo's HTTPS API.

1. Sign up at <https://www.brevo.com> (no card).
2. **Senders, Domains & Dedicated IPs → Senders → Add a sender**: verify a
   single email address you own (no domain purchase needed).
3. **SMTP & API → API Keys → Create a new API key**.
4. In Render:
   - `EMAIL_PROVIDER` = `brevo`
   - `BREVO_API_KEY` = the key
   - `DEFAULT_FROM_EMAIL` = the verified sender, e.g.
     `Skulmark <you@example.com>`
5. Redeploy. Test a password reset for an email user.

If `EMAIL_PROVIDER=brevo` is set without `BREVO_API_KEY`, the app refuses to
start (fail fast) instead of silently losing mail.

## 6. Termii SMS (optional)

1. Create a Termii account and fund it (the only real cost).
2. Get the API key and an approved sender ID.
3. In Render: `SMS_BACKEND=termii`, `TERMII_API_KEY`, `TERMII_SENDER_ID`.
4. Redeploy and test a phone password reset.

Without Termii, keep `SMS_BACKEND=console` and use the **T7d temporary
password** flow for users with no email. The pilot can run at ₦0.

## 7. Nightly backups (GitHub Actions)

The workflow is `.github/workflows/backup.yml`; its cron is daily at 01:00 UTC
(02:00 Lagos) and it can be started manually.

> **The cron is a request, not a promise.** GitHub delays scheduled workflows
> under load: the pilot's first six successful runs landed between **12:00 and
> 16:00 UTC**, not 01:00. The backup is still daily and unattended — just do not
> tell a parent it runs at 02:00. Verified 2026-12-15: runs #8-#13 green,
> `backups/` rotated to exactly 7 objects, newest file parsed and checked.

1. GitHub repo → **Settings → Secrets and variables → Actions**.
2. Add these repository secrets:
   - `SECRET_KEY` (same as Render)
   - `ALLOWED_HOSTS` (`skulmark.onrender.com`)
   - `DATABASE_URL` (Neon **direct**, no `-pooler`)
   - `AWS_S3_ENDPOINT_URL`, `AWS_S3_REGION_NAME`
   - `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
   - `BACKUP_BUCKET` (`skulmark-medias`)
3. **Actions → backup → Run workflow** once.
4. Confirm a file appears in B2 under `backups/`.
5. Old remote copies are rotated: the newest 7 are kept.

### Restore drill (do this once)

**Verified on 2026-12-04** with the real backup: 1,993 objects loaded in 8 s
into a throwaway database, every count matched, and a new row inserted
afterwards without a primary-key collision.

Never restore over the live database. Restore into a **scratch database**,
prove it is readable, then drop it.

```powershell
# 1. Download the newest file from B2 (bucket skulmark-medias, prefix backups/)
#    to ./backups/.  Do not use the file for anything but the drill.

# 2. Create an empty scratch database (psql, pgAdmin, or a Neon branch).
createdb skulmark_restore_drill

# 3. Build the schema, then load the dump into it.
$env:DB_NAME = "skulmark_restore_drill"
python manage.py migrate --noinput
python manage.py loaddata "backups\school-saas-backup-YYYYMMDD-HHMMSS.json"
```

Expect `Installed 1993 object(s) from 1 fixture(s)` for the Five Star data.
Then check it is real data, not just rows:

```powershell
python manage.py shell -c "from apps.schools.models import School; from apps.students.models import Student; from apps.fees.models import Invoice, Payment; print(School.objects.count(), Student.objects.count(), Invoice.objects.count(), Payment.objects.count())"
```

Expected `1 74 74 4`. Then drop the scratch database (`dropdb
skulmark_restore_drill`) and clear the variable:

```powershell
Remove-Item Env:\DB_NAME
```

Two facts worth knowing, both verified:

- **`loaddata` resets the sequences for you.** Explicit primary keys in the
  dump do not advance PostgreSQL's counters, but Django fixes this at the end
  of `loaddata`, so the first real insert after a restore cannot collide. (The
  one-off `COPY` seeding on 2026-12-04 did *not* do this and needed
  `sqlsequencereset` by hand — a restore through `loaddata` does not.)
- **A restore into a non-empty database fails** with duplicate-key errors,
  which is exactly why the drill uses a scratch database.

Never restore over the live database without a fresh backup first.

## 8. Verification checklist

- [ ] `https://skulmark.onrender.com` loads over HTTPS (first load after
      idle may take ~1 minute). *Verified from outside the owner's network on
      2026-12-15 — `/health/` returned `{"status": "ok", "database": "ok"}`,
      the login page rendered and the CSS was served — but not yet in the
      owner's browser: that PC cannot reach Render's edge (see Troubleshooting).*
- [ ] Login works; 5 wrong passwords lock the account.
- [ ] Password reset email arrives (Brevo sender verified).
- [ ] If Termii is funded, the SMS code arrives on a real phone.
- [ ] Upload a document → redeploy → the document still downloads (B2).
- [ ] A report-card PDF downloads and looks correct (Pango in Docker).
- [x] The `backup` workflow is green and a file appears in B2 `backups/`.
      *Verified 2026-12-15: six consecutive scheduled runs (#8-#13) green,
      7 objects rotated in `backups/`, newest file downloaded and parsed
      (1,997 objects, 35 models, 628 audit rows, Five Star).*
- [x] Production DB contains only real data. *Verified 2026-12-15 from the
      backup contents: 1 school, 11 users, 74 students, 74 invoices, 4 payments.*
- [x] `python manage.py check --deploy` shows no errors (warnings about
      HSTS subdomains/preload are expected until the domain exists).
      *Verified 2026-12-15: no errors, only W005/W021.*
- [ ] When HTTPS is confirmed, set `SECURE_HSTS_SECONDS=31536000` and
      redeploy.

## 9. Local production smoke test

Before pushing, run the same checks locally:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.production"
$env:SECRET_KEY = "local-smoke-only"
$env:ALLOWED_HOSTS = "localhost,127.0.0.1"
$env:DATABASE_URL = "postgresql://school_saas:...@localhost:5432/school_saas"

python manage.py check
python manage.py check --deploy
python manage.py collectstatic --noinput
python manage.py migrate --noinput
```

Then `pytest -q` must still pass. Docker build (optional):

```powershell
docker build -t skulmark .
docker run --rm -p 10000:10000 --env-file .env skulmark
```

The container now runs `start.sh`, which migrates the database it is pointed
at. With `.env` in hand that is the **real Neon** database — safe only because
the schema is already applied, but never point this at a database you do not
want touched.

## 9b. Seeding a school from the local database (optional)

Only if you want live to start with data you already entered on the PC
(done once for Five Star on 2026-12-04). Rules first:

- Copy **one school**, never the whole dev database. The test schools
  (`Ade Ewa Academic`, `Bright Future Academy`, `T`) and their audit noise
  must not go live.
- Neon must be **empty** (`schools_school` = 0). Abort otherwise.
- Do it in **one transaction**. If anything looks wrong afterwards:
  `DROP SCHEMA public CASCADE; CREATE SCHEMA public;` then `migrate` again.
- Take a `db_backup` immediately after the load and before anything else.

**Do not use `loaddata`.** From this PC the link to Neon is ~190 ms per round
trip, and `loaddata` sends one INSERT per row: 2,000 rows became 2,000 round
trips and did not finish in 10 minutes. PostgreSQL `COPY` sends one stream per
table — the same 1,993 rows load in about 20 seconds.

Four things that will bite you, in the order they bite:

1. **Fixture shape.** In Django JSON fixtures the primary key is `obj["pk"]`,
   not inside `fields`. A ForeignKey's DB column is `field.column`
   (`user_id`) while its fixture key is `field.name` (`user`). `COPY` needs
   the column names; the values come from the field names.
2. **Sequences.** Explicit ids do not advance PostgreSQL sequences, so the
   next real insert collides. Run `sqlsequencereset` for every app in the same
   transaction (39 statements for this project).
3. **Timestamps.** Django's JSON serializer writes datetimes to milliseconds
   (`.808Z`) while PostgreSQL keeps microseconds (`.808397`). Load, then copy
   the exact values into a temp table and `UPDATE ... FROM` (923 rows here).
4. **Files.** FileField rows point at keys in B2. Local `media/` files are not
   there, so skip `documents.Document` and re-upload on live.

Verify with a checksum, not a row count: on both databases run
`COPY (SELECT * FROM "<table>" WHERE id IN (<copied pks>) ORDER BY id) TO STDOUT`
after `SET timezone='UTC'`, and compare the md5. Five Star: 33/33 tables
identical.

## 10. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Build fails: `No module named whitenoise` | `requirements.txt` was not pushed. Push the current file. |
| `DisallowedHost` | `ALLOWED_HOSTS` does not contain the exact `onrender.com` host. |
| `CSRF verification failed` | Add `https://<host>` to `CSRF_TRUSTED_ORIGINS`. |
| 502 after a deploy | Check the logs; usually a missing env var (`SECRET_KEY`, `ALLOWED_HOSTS`) or a failed migration. |
| Static files unstyled | `collectstatic` did not run; check that the Docker Command is `sh /app/start.sh` and `STATIC_ROOT` is set. |
| `collectstatic: error: unrecognized arguments: && python manage.py migrate ...` | The Docker Command was written as one shell line. Render does not use a shell there; set it to `sh /app/start.sh`. |
| `dj_database_url.UnknownSchemeError: Scheme '://' is unknown` | `DATABASE_URL` has no scheme. It must start with `postgresql://` and be the Neon **pooled** string (host contains `-pooler`). |
| `sh: /app/start.sh: not found` | The script was saved with CRLF line endings. `.gitattributes` forces LF; re-clone or run `git add --renormalize .`. |
| Uploads fail with a checksum header error | The S3 client config already sends checksums only when required; confirm `AWS_S3_CLIENT_CONFIG` is not overridden. |
| Email never arrives | `EMAIL_PROVIDER` is still `console`, or the Brevo sender is not verified. |
| Login lockout behaves oddly | Confirm `AXES_IPWARE_PROXY_COUNT=1` (Render proxy). |
| First request of the day is slow | Expected: Render Free cold start (~1 minute). |
| Neon `too many connections` | Use the pooled URL on Render, keep `CONN_MAX_AGE=0`. |
| `db_backup --upload` fails in Actions | Check the direct Neon URL and the B2 secrets; the local file is kept on failure. |
| `SSL: UNEXPECTED_EOF_WHILE_READING` or `schannel: failed to receive handshake`, browser shows a blank error | The network cannot reach Render's edge. `*.onrender.com` and `dashboard.render.com` both resolve to `216.24.57.16/.18`; if TLS to those fails while `render.com` and `api.render.com` work, it is the ISP path, not the app. Confirm from a phone hotspot or VPN (seen on the owner's PC 2026-12-15). |

## 11. Custom domain (later)

1. Buy `skulmark.com` (or `.app`).
2. Render → **Settings → Custom Domains** → add the domain; create the
   DNS records Render shows.
3. Update `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.
4. Raise `SECURE_HSTS_SECONDS` to `31536000` after HTTPS is confirmed.
