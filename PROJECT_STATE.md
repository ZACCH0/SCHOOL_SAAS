# PROJECT STATE

Single source of truth for where the project stands. Rules for updating it are in `AGENTS.md` section 9.

**Last updated:** 2026-12-17 (T21 complete: owner verified T21b gallery, T21c news and T21d admissions page in the browser — "all check well". T21a-T21d are DONE (verified). Gallery remake command cleanup: it now skips every stored picture already 1200×900 instead of guessing old blurred borders (which over-cropped pk6/pk12); those two local rows were restored from their originals and all 12 local pictures visually checked. Suite **852 passed**; the owner's `templates/accounts/login.html` whitespace tidy is now committed (`4d85855`) and the working tree is clean. T18 items 2-4 still blocked by the owner's network, which cannot reach `*.onrender.com`)
**Current phase:** Modules 1-4 hard complete. Agreed order 2026-11-12: T17 (verified) → T18 deploy → T20 profile photos → T21 public school pages → final UI pass; Analytics stays optional (owner decides later).
**Current task:** **T21 COMPLETE — DONE (verified by owner 2026-12-17): T21a, T21b, T21c, T21d all verified in the browser ("all check well").** T21a public page foundation + Website settings (commit `5553a80`, migration `schools.0004`); T21b gallery manager (`/website/gallery/`) + public gallery (`/schools/<slug>/gallery/`) with uniform 4:3 tiles and photo viewer (commit `85cf09f`, migration `website.0001`); T21c news (`NewsPost`, migration `website.0002`, manager `/website/news/`, public `/schools/<slug>/news/`, home "Latest news") and T21d public admissions info page (`/schools/<slug>/admissions/`, `School.admissions_text`, migration `schools.0005`, commit `ebfde5b`). Gallery framing was reworked on 2026-12-17 into a solid edge-to-edge 1200×900 4:3 crop (top-biased centre), with EXIF rotation and the `remake_gallery_photos` command (commit `bf28e4d`; command later simplified to skip any picture already 1200×900). **852 passed.**

**Next task (exact steps):** **Build the final UI pass** (T19 remainder: palette pass on remaining indigo/slate templates and canvas matching for teacher/parent/bursar pages; receipt design waits for the owner's latest design). *(B) As soon as a network can reach Render:* (1) confirm `https://skulmark.onrender.com/health/` in a browser; (2) walk the live pages as `zacch_owner` — report-card PDF, invoice print, one date/time check; (3) upload a document on live, redeploy, download it again — **the B2 round-trip has still never been exercised through the live UI**; (4) Brevo (key already in hand): Render → Environment, set `EMAIL_PROVIDER=brevo`, `BREVO_API_KEY`, `DEFAULT_FROM_EMAIL` = the verified sender, Manual Deploy, then send one real password reset; (5) finish `DEPLOY.md` §8. **Separate bug to fix: the site was asleep at 00:24 UTC although Monitor 1 should keep it awake — check the UptimeRobot monitor's state and URL.** Note: the next Render deploy will also apply the photo + public-page migrations (`accounts.0004`, `students.0002`, `schools.0004`, `schools.0005`, `website.0001`, `website.0002`). **After the next live deploy, run `python manage.py remake_gallery_photos` against production so the live gallery pictures also get the 1200×900 frame (command is safe to rerun; local gallery already done).** Optional, owner decides: `healthCheckPath: /health/` in `render.yaml`.

## Resume point — start here next session (2026-12-17, after T21 verified)

**Nothing is half-finished.** T21 (T21a, T21b, T21c, T21d) is complete, tested, committed and **verified by the owner in the browser on 2026-12-17**. Migrations `schools.0004`, `schools.0005`, `website.0001` and `website.0002` are applied in the local dev database; the next Render deploy applies them automatically.

1. **Working tree is clean.** `templates/accounts/login.html` (the owner's whitespace tidy) was committed as `4d85855`; the gallery remake cleanup is in `5a79d6c` + docs `b383a0f`.

2. **Next build task:** final UI pass (T19 remainder / palette pass and canvases). T18 items 2-4 stay blocked until a network can reach `*.onrender.com`.

3. **State to trust:** `852 passed`, `manage.py check` clean, `makemigrations --check` no changes, CSS rebuilt. Branch `main` **pushed to `origin/main` on 2026-12-17** (`7181fe9`); H6 GitHub Actions run pending/check the Actions tab.

Live-site steps are in "Next task" above and in `DEPLOY.md` §8.

## Task board

Statuses: `TODO`, `IN PROGRESS`, `DONE (unverified)`, `DONE (verified)`.

| ID | Task | Status | Evidence |
|---|---|---|---|
| T0 | Master prompt, brief, requirements and agent rules written | DONE (verified) | Files exist |
| T1 | Project skeleton, split settings, `.env`, PostgreSQL, pytest | DONE (verified) | Server runs, pytest runs |
| T2 | Custom user (`apps/accounts`) | DONE (verified) | 3 tests passed |
| T3 | `School` and `Membership` (`apps/schools`) | DONE (verified) | 7 tests passed |
| T4 | Tenant base model and `AcademicSession` (`apps/academics`) | DONE (verified) | Owner confirmed it worked (13 tests expected) |
| T5 | `AcademicPeriod` | DONE (verified) | 21 tests passed, migration academics.0002 applied |
| T6 | Active school middleware and `role_required` | DONE (verified) | Included in 49 passed |
| T7a | Tailwind (standalone CLI), base layout, home page, `core` app | DONE (verified) | Styling confirmed; included in 49 passed |
| T7b | Login, logout, school chooser, dashboard landing, `selectors.py` | DONE (verified) | 49 passed on 2026-10-19 |
| T7c | Password reset (email based) | DONE (verified) | 53 passed |
| T7d | Admin resets a user's password (temporary password, forced change) for users without email | TODO (proposed) | Owner has not yet approved |
| T8 | Classes, sections, levels (Primary/JSS/SS activatable), subjects, class subjects, teacher assignments per session, class teacher | DONE (unverified by owner in browser) | T8a DONE (verified, 118 passed). T8b-1 services DONE (verified, 141 passed). T8b-2 views, forms, templates DONE (verified, 162 passed on 2026-10-26). Owner chose sections as a separate table (option A) |
| T9 | Students and parents (parent with many children, history across promotions) | DONE (verified by owner) | T9a data model, T9b services, T9c pages. 199 tests passed; owner consulted on admission numbers: manual entry stays, no auto-numbering for now |
| T10 | Attendance | DONE (unverified by owner in browser) | T10a model, T10b services, T10c pages. 227 tests passed on 2026-10-26; tenant isolation, role matrix, audit and read-only history covered |
| T11 | Admissions | DONE (verified by owner 2026-11-01) | T11a model `fe70a0d`, T11b services `7eb0eba`, T11c pages `170ca17`; owner walked the full pipeline live; 26 admissions tests, 415 suite passed |
| T7d | Admin resets a user's password (temporary password, forced change) for users without email | DONE (unverified in browser) | Commit `52a3727`; 8 tests in apps/accounts/test_password_admin.py; 389 passed |
| T12 | Assessments, results, grading, workflow, report cards (PDF) | DONE (verified) | T12a verified 2026-10-28; T12b/c workflow + notifications verified in browser; T12d PDF verified; T12e ranking/totals/attendance + HTML restyle approved by owner 2026-10-30. 381 tests passed |
| T13 | Finance: fee structures, invoices, payments, receipts, balances | DONE (verified by owner 2026-11-16) | T13a model, T13b services, T13c pages. 257 tests passed on 2026-10-26; idempotent payments, no overpay, audit, tenant isolation. Invoice print fixed in round 2 (`9c9e965`). OPEN: receipt design — owner will supply the latest design (with the final UI pass) |
| T14 | Dashboards, announcements, notifications, timetable | DONE (verified) | T14a verified 2026-11-03 (`4800bdc`); T14b verified 2026-11-04 (36 timetable tests); T14c dashboards verified by owner 2026-11-16 with real data (incl. bursar dashboard via test bursar1 + audited payments) — accepted as-is; notices card kept; teacher/parent/bursar canvas matching deferred to the final UI pass |
| T15 | Documents, analytics, audit log — T15a audit log DONE (verified by owner), T15b documents DONE (verified by owner 2026-11-04) | IN PROGRESS (analytics optional/later) | 10 audit + 21 documents tests; 517 passed |
| T16 | Security hardening (login attempt limiting, backups, file security, production settings) | DONE (verified) | db_backup + rotation + DEBUG guard, 7 tests, commit `12d30b3`; identifier-lockout regression test; H1-H5 already covered axes/audit/file security/prod settings. Verified 2026-11-12: real dump under `backups/` + GitHub Actions run #20 green |
| T17 | REST API (only where useful) | DONE (verified by owner 2026-11-16) | Read-only API v1: `apps/api` (token login + me/children/announcements/timetable/child-results), 37 tests, suite 604, commit `005a715` |
| T18 | Production deployment (Render) and school pilot | IN PROGRESS | **LIVE and owner-verified 2026-12-04**: `/` 200 via gunicorn, HSTS on, CSS served, owner logged in as `zacch_owner`. Neon (pooled + direct, 53 migrations / 50 tables), B2 private bucket verified, Five Star data in Neon (1,993 rows / 33 tables, md5-identical). New `/health/` probe (DB-checked, 9 tests). **Backup chain proven**: upload to B2 `backups/` (540 KB, 1,996 objects, read back OK) + full restore drill into a scratch DB (1,993 objects in 8 s, counts matched, sequences OK, post-restore INSERT worked). Suite **646 passed**. Remaining: push, walk live pages, Brevo, GitHub secrets + workflow run, §8 checklist. **2026-12-09: the nightly backup had never run — all 6 scheduled runs failed (2026-12-02 → 12-08) and B2 still holds only the manual 12-04 object. No data lost: the live DB is byte-for-byte unchanged since 12-04 (1,996 objects, delta +0). Path proven locally (dump + B2 PUT/GET/DELETE); preflight added so the next failure names the bad secret (`38e14d7`, 652 passed). FIXED same day: owner added the 8 secrets, run #7 green, B2 now holds 2 objects and the uploaded file was downloaded and validated (1,996 objects, Five Star). **2026-12-15: the unattended schedule is PROVEN** — runs #8-#13 (12-09 → 12-14) all green with nobody clicking, B2 `backups/` rotated to exactly **7 objects**, and the newest file was downloaded and parsed (1,997 objects, 628 audit rows, Five Star). Remaining: walk live pages, Brevo, §8 — blocked for now because the owner's network cannot reach `*.onrender.com` at TLS level (app verified healthy from outside) |
| T7e | Login by phone or email with password; one-time codes (email free, SMS paid) only for activation and password reset; per-school SMS credit and rate limits | DONE (owner verified 2026-11-10) | Commit `3da4f47`; 66 accounts tests; 559 suite |
| H1 | Production settings file and clean `check --deploy` | DONE (verified) | 78 passed; check --deploy has no errors, only W005/W021 (HSTS subdomains and preload) left on purpose until deployment |
| H2 | Login attempt limiting (django-axes, 5 failures per username+IP, 15 minute lock) | DONE (verified) | 82 passed; T16 added the email/phone identifier lockout regression test |
| H3 | Audit log foundation (`apps/audit`: append-only AuditLog, `record()` service, login/logout signals, read-only admin) | DONE (verified) | 92 passed |
| H4 | Safe lookup helpers for views (`get_for_school_or_404`, `SchoolScopedMixin`, `RoleRequiredMixin`) | DONE (verified) | 78 passed |
| H5 | Logging to console (platform captures it) with levels from env; error alert emails come at deployment | DONE (verified) | Owner confirmed pytest works; test count not shown (94 expected). Test suite also uses a fast hasher via `config/settings/test.py` |
| H6 | GitHub Actions running tests on every push | DONE (unverified) | Workflow `.github/workflows/tests.yml` committed `188e453` (green run still to be seen after push) |
| T19 | UI: apply brand palette and app shell to real templates (phases U0 to U2) | DONE (verified) | U0, U1 (58 passed), U2 (68 passed). Real pages are built by the owner with OpenCode from the design canvas |
| T19b | Nav shell rebuilt to canvas: desktop sidebar (no top bar), tablet Menu drawer, phone bottom tab bar for ALL roles | DONE (unverified in browser) | +4 tests in app shell, 440 passed |
| T20 | Profile photos for students, teachers, parents (needs Pillow and file storage) | DONE (unverified by owner) | T20a commit `0329464`: `User.photo` + `Student.photo` (`ImageField`, migration `accounts.0004`, `students.0002`), `apps/core/photos.py` (2 MB cap, Pillow-verified bytes, re-encode to JPEG ≤512 px, fresh key per upload), `apps/classes/selectors.py::is_form_teacher`, services `set_own_photo` / `set_student_photo` with audit. 15 tests. T20b commit `71fb56b`: `/accounts/profile/` page + own-photo upload, pen badge component `templates/components/avatar.html`, badge on the pupil page, "My profile" link in both sidebars, dev media serving. 20 more tests; suite **687 passed**. Pillow was already installed (WeasyPrint dependency) so no new package. **T20c commit `87dc79e`: avatar + pen badge on each attendance-register line for the form teacher / office (same rule, one class-level check per page, not per pupil), optional `next` return validated by `url_has_allowed_host_and_scheme` so the upload lands back on the register, `Student.initials` property. 12 tests; suite **699 passed**. The T20 teacher-permission gap is closed; owner confirmed the register badge works 2026-12-16** |
| T21 | School public home page with gallery, news, admissions; own subdomain per school | DONE (verified) | **T21a DONE (verified by owner 2026-12-17)**, commit `5553a80`: `School` public fields + migration `schools.0004`, new `apps.website` (public page `/schools/<slug>/`, owner/admin settings `/website/`, subdomain middleware for `PUBLIC_BASE_DOMAIN` and dev `.localhost`), 46 tests. **T21b DONE (verified by owner 2026-12-17)**, commit `85cf09f`: `GalleryPhoto` model (migration `website.0001`), manager `/website/gallery/` (batch upload, captions, show/hide, parental-permission warning), public "Life at school" preview (6) + full gallery `/schools/<slug>/gallery/`, 39 new tests. **T21c DONE (verified by owner 2026-12-17)**: `NewsPost` model (migration `website.0002`), manager `/website/news/` (list, New post, Edit/hide), home "Latest news" preview (3 newest titles + dates), full public news page `/schools/<slug>/news/`, News nav link only when published posts exist, 38 new tests. **Public gallery redesigned 2026-12-17**: uniform 4:3 tiles with caption overlay and hover zoom on the home preview and full gallery, touch-friendly photo viewer (previous/next, arrow keys, counter, caption, backdrop/Esc close), `#photo-<pk>` deep links from home tiles; 4 new tests, suite **827 passed**. **Gallery framing fix 2026-12-17 (DONE, verified by owner 2026-12-17):** gallery uploads are cropped edge to edge to a fixed 1200×900 4:3 frame (top-biased centre), EXIF rotation applied on upload, `remake_gallery_photos` command crops any stored picture not already 1200×900 (and skips the rest, safe to rerun); local 12 pictures remade and visually checked, 839 passed at first, then 852 with T21d, commit `bf28e4d`; command cleanup commit `5a79d6c` restored local pk6/pk12 from their originals after seam guessing over-cropped them. **T21d DONE (verified by owner 2026-12-17):** public admissions info page `/schools/<slug>/admissions/`, `School.admissions_text` in Website settings (migration `schools.0005`), "Apply now"/"Apply for admission" buttons point to it, 13 new tests, suite **852 passed**. Owner verified T21b/c/d in the browser: "all check well" |
| P1 | Parent portal step 1: My children page (parents only, own-school links) | DONE (verified by owner 2026-10-29) | apps/portal; 8+ tests; 353 passed |
| P1b | Office creates parent accounts (Parents list + Add parent, audited) | DONE (verified by owner 2026-10-29) | apps/students:parent_list/create; owner registered parent1 flow |
| P2 | Parent portal step 2: child page (published results + fee balances, read-only) | DONE (verified by owner 2026-10-29) | 16 portal tests; 372 passed |
| P3 | Parent portal step 3: report card HTML + PDF for linked parents | DONE (verified) | Owner opened/downloaded the PDF from the portal; label size fixed on their feedback. 20 portal tests; 376 passed |

## Task log (newest first)

### Owner login template tidy committed (2026-12-17, docs only)
- **Owner's edit:** `templates/accounts/login.html` — removed two blank lines after `{% extends %}` and `{% block title %}` (whitespace only)
- **Checks:** `manage.py check` clean; `apps/accounts` tests **91 passed**. No migrations, no CSS change
- **Commit:** `4d85855 chore: tidy login template spacing`
- **Working tree:** clean

### Gallery remake command: skip photos already 1200×900; restore local pk6/pk12 (2026-12-17, 852 passed)
- **Why:** the first solid-crop pass detected old blurred borders by seams and re-cropped 12 already-correct pictures; two local rows were damaged — **pk6** (`e0dbec02...jpg`, assembly hall) became all blur and **pk12** (`c32397e4...jpg`, six pupils at the railing) became an over-zoomed close-up of two faces
- **`apps/website/management/commands/remake_gallery_photos.py`:** removed `BAR_SEAM_MIN`, `_seam_scores`, `_best_symmetric_pair` and `blurred_border_box`; any stored file already exactly `GALLERY_PHOTO_SIZE` (1200×900) is skipped, so the command is idempotent; older pictures in any other shape are EXIF-rotated, cropped to fill 1200×900 with `frame_gallery_picture`, saved under a fresh name and the old file deleted. Messages: "Would crop N gallery photo(s); M already 1200 x 900." / "Cropped N ...; M already 1200 x 900."
- **`apps/website/test_gallery.py`:** remake test now uses one old-shaped photo (736×1104) and checks dry-run, real crop to 1200×900, solid corners and skip on rerun; removed the old blurred-border fixture/test case
- **Local data:** restored pk6 from `~/Downloads/23930051081e2ab452d7c57678adfa5b.jpg` and pk12 from `~/Downloads/e942ccab01c7ca9570117f45d423fbff.jpg` through `read_gallery_photo`; old damaged files deleted; all 12 files under `media/photos/website/gallery/2026/12/` are now 1200×900 and visually checked via contact sheet (pk6 assembly hall, pk12 railing group restored)
- **Checks:** `pytest` **852 passed**, targeted `apps/core/test_photos.py apps/website/test_gallery.py` 56 passed, `manage.py check` clean, `makemigrations --check --dry-run` no changes, CSS rebuilt, `remake_gallery_photos --dry-run` → "Would crop 0 gallery photo(s); 12 already 1200 x 900."
- **Files:** `apps/website/management/commands/remake_gallery_photos.py`, `apps/website/test_gallery.py`
- **Commit:** `5a79d6c fix: skip gallery photos already at 1200 x 900 when remaking`
- **Known issue:** live Render gallery pictures still need `python manage.py remake_gallery_photos` after the next deploy (it will now only touch pictures not already 1200×900); owner's `templates/accounts/login.html` remains uncommitted and untouched

### T21 owner verification (2026-12-17, docs only)
- **Owner confirmed** T21b (gallery + solid crop), T21c (news) and T21d (admissions page) in the browser: "all check well". T21a was verified earlier the same day, so **T21 is COMPLETE (verified)**
- No code, tests or migrations changed by this docs update. Suite remains **852 passed**
- **Uncommitted, left untouched:** `templates/accounts/login.html` (owner's UI edit), `apps/website/management/commands/remake_gallery_photos.py` and `apps/website/test_gallery.py` (later edits reverting blurred-border detection; targeted tests pass)

### T21d: public admissions info page (2026-12-17, 852 passed)
- **Why:** T21d of the agreed split — the public home page's **Apply now** button and **Apply for admission** buttons only jumped to the on-page admissions band. No online application form (agreed; stays FUTURE)
- **Model (`apps/schools/models.py`, migration `schools.0005_school_admissions_text`):** new `School.admissions_text` (`TextField(blank=True)`) — school-entered admissions information (how to apply, what to bring, requirements). Migration applied locally
- **Website settings (`apps/website/forms.py`, `services.py`, `views.py`):** `WebsiteSettingsForm` gains a 5-row "Admissions information" textarea (optional, with help text); `TEXT_FIELDS` and `views.INITIAL_FIELDS` gain `admissions_text`, so the existing owner/admin save path strips it, audits `website.settings_updated` with `fields`, and says "Nothing changed." when untouched
- **Public page (`apps/website/views.py`, `public_urls.py`, `templates/public/admissions.html`):** `/schools/<slug>/admissions/` (`public:admissions`, `@require_safe`, active school only) shows a title band with Back to home, a status card ("Admissions are open for {current session}" with the phone, or "Contact the school office to ask about admission."), the school's admissions text (hidden when empty), classes offered from the configured programmes with "Admissions open" chips, and a contact card (address/phone/email). No form, no private records
- **Links (`templates/public/_header.html`, `templates/public/school_home.html`):** header **Apply now** and both home **Apply for admission** buttons now go to the admissions page; no `#admissions` anchor remains
- **Selectors (`apps/website/selectors.py`):** `public_shell_context` now carries `current_session` (fetched once there); `public_home_context` no longer fetches it again
- **Tests (13 new):** `apps/website/test_admissions.py` (11) — page renders school text and contact, escaping/paragraphs, open status + classes with current session, contact wording without a session, hidden text section, empty school page, other school's text and pupil names absent, unknown/inactive 404, POST 405, `.localhost` subdomain `/admissions/`, apply buttons link to the page; `apps/website/test_settings.py` (2) — admissions text saved through the form, trimmed, audit metadata, shown on the public page; settings page prefill; payload helper updated
- **Checks:** CSS rebuilt, `manage.py check` clean, `makemigrations --check --dry-run` no changes, full suite **852 passed**; manual dev check `/schools/ade-ewa-academic/admissions/` → 200, home has 3 apply links and no `#admissions` anchor
- **Files:** `apps/schools/models.py`, `apps/schools/migrations/0005_school_admissions_text.py` (new), `apps/website/{forms,services,views,selectors,public_urls}.py`, `apps/website/test_admissions.py` (new), `apps/website/test_settings.py`, `templates/public/admissions.html` (new), `templates/public/_header.html`, `templates/public/school_home.html`
- **Commit:** `feat: public admissions info page (T21d)`
- **Known issue:** owner has not checked T21b/T21c/T21d in the browser yet; the working tree also contains later edits to `remake_gallery_photos.py` and `test_gallery.py` not made this session (left uncommitted)

### Gallery crop: solid edge-to-edge 4:3 frame replacing the blurred backdrop (2026-12-17, 839 passed)
- **What changed:** the previous blurred-backdrop framing was reworked to a solid `ImageOps.fit` crop into 1200×900 with `GALLERY_CROP_CENTERING = (0.5, 0.12)` — tall pictures keep their upper part (faces), wide pictures keep their middle; phone photos still turned upright via EXIF first
- **`apps/core/photos.py`:** removed `GALLERY_BACKDROP_*`; new `frame_gallery_picture(picture)` and simplified `read_gallery_photo(upload)`
- **`remake_gallery_photos`:** now also recognises pictures stored in the old blurred-border frame (seam detection `BAR_SEAM_MIN = 10.0`, `blurred_border_box`) and crops the sharp centre out before fitting; pictures already filling 1200×900 with no border are skipped (safe to rerun); messages now "Cropped N gallery photo(s); M already fill 1200 x 900."
- **Template:** `templates/website/gallery.html` upload hint explains the edge-to-edge crop
- **Tests:** `apps/core/test_photos.py` rewritten for crop behaviour; `apps/website/test_gallery.py` remake test covers an old-shape and a blurred-border row, checks solid corners and idempotent rerun
- **Local data:** all 12 local gallery pictures remade again under `media/photos/website/gallery/2026/12/` and verified 1200×900
- **Checks:** `manage.py check` clean, `makemigrations --check --dry-run` no changes, full suite **839 passed**
- **Files:** `apps/core/photos.py`, `apps/core/test_photos.py`, `apps/website/management/commands/remake_gallery_photos.py`, `apps/website/test_gallery.py`, `templates/website/gallery.html`
- **Commit:** `bf28e4d feat: crop gallery photos to fill the 4:3 frame edge to edge`
- **Known issue:** live Render gallery pictures still need `python manage.py remake_gallery_photos` after the next deploy; owner has not checked the crop in the browser yet

### Gallery framing fix: every uploaded photo becomes a uniform 4:3 frame (2026-12-17, 838 passed)
- **Owner report:** the public gallery pictures still did not look good — not well organised or positioned. Asked for a fixed dimension applied after upload that respects the uploaded picture
- **Root cause:** stored gallery pictures kept their phone/camera shapes (e.g. 736×1104, 1067×1600 portrait, 1080×720 landscape), while the public tiles are 4:3 with `object-cover`, so portraits were center-cropped and heads/feet were cut. Upload also ignored the EXIF orientation tag, so sideways phone shots stayed sideways after re-encoding
- **Owner choice (asked with options):** **"Same 4:3 frame, full photo"** — on upload each gallery picture is remade at exactly 1200×900; the whole picture is fitted inside with nothing trimmed, and the empty space is filled with a soft blurred, darkened copy of the same picture. Existing 12 local gallery photos remade the same way
- **`apps/core/photos.py`:** `GALLERY_PHOTO_SIZE = (1200, 900)`, `GALLERY_BACKDROP_BLUR = 36`, `GALLERY_BACKDROP_BRIGHTNESS = 0.6`; shared `_read_picture()` now applies `ImageOps.exif_transpose()` before re-encoding (fixes sideways phone photos for profile, pupil, hero/about and gallery uploads); new `read_gallery_photo()` = cover-fit blurred/darkened backdrop + centered contain-fit foreground (small pictures scaled up to fill one side), JPEG quality 85. Hero/about still use `read_photo(max_side=1600)`
- **`apps/website/services.py`:** `add_gallery_photos` now uses `_gallery_content()` → `read_gallery_photo()`; same 2 MB / Pillow / batch checks and messages
- **Management command `apps/website/management/commands/remake_gallery_photos.py`:** loops over every `GalleryPhoto`, saves each old-shaped picture as a fresh 1200×900 file (new name so caches miss), updates the row, deletes the old file; skips pictures already exactly 1200×900 so rerunning is safe; `--dry-run` reports only. Ran locally: `Remade 12 gallery photo(s); 0 already 1200 x 900.` — all 12 files under `media/photos/website/gallery/2026/12/` are now 1200×900 and visually checked (portrait keeps the whole person with blurred sides, landscape keeps full width with blurred top/bottom)
- **Template:** upload hint in `templates/website/gallery.html` now says every photo is re-made as a 1200 × 900 (4:3) frame and the whole picture is kept
- **Tests (11 new):** `apps/core/test_photos.py` (9) — every input shape becomes exactly 1200×900 JPEG; tall picture keeps top/middle/bottom bands with darkened blurred sides; wide picture keeps left/middle/right; a 4:3 picture fills the frame with no backdrop; EXIF orientation 6 phone photo turned upright for `read_photo` and `read_gallery_photo`; small picture scaled up. `apps/website/test_gallery.py` (+2, 1 updated) — portrait + landscape uploads both stored 1200×900; `remake_gallery_photos` dry-run, real run (new name, old file removed, 1200×900), rerun skips; existing upload test expects 1200×900
- **Checks:** CSS rebuilt, `manage.py check` clean, `makemigrations --check --dry-run` no changes, full suite **838 passed** (827 + 11)
- **Files:** `apps/core/photos.py`, `apps/core/test_photos.py` (new), `apps/website/services.py`, `apps/website/test_gallery.py`, `apps/website/management/__init__.py`, `apps/website/management/commands/__init__.py`, `apps/website/management/commands/remake_gallery_photos.py` (new), `templates/website/gallery.html`, `static/css/output.css`
- **Commit:** `feat: remake gallery photos into uniform 4:3 frames`
- **Known issue:** live Render/Neon/B2 gallery pictures are still the old shapes until `python manage.py remake_gallery_photos` is run against production; they render as before until then. Owner has not checked the new frames in the browser yet

### Public gallery redesign: uniform tiles and a real photo viewer (2026-12-17, 827 passed)
- **Owner request:** when photos are uploaded they should show on the public pages at the same width and look good — "design them like a real gallery" from a UI/UX designer's point of view
- **Approach (presentation only, no model/upload change):** every stored picture already keeps its full frame; the public pages now show each one in an identical **4:3 tile** (`aspect-[4/3] w-full object-cover`) so tiles line up to the pixel whatever the original size, shape or orientation. Nothing is physically cropped or re-saved, and the viewer shows the full uncropped image
- **Public gallery (`templates/public/gallery.html`):** white title band (school name, "Life at school", real photo count "3 photos from …", "Back to home"); grid 2 columns on phone, 3 on tablet, 4 on desktop (`grid-cols-2 sm:grid-cols-3 lg:grid-cols-4`); each tile is a `<a>` with `id="photo-<pk>"`, lazy-loaded image, caption in a dark gradient overlay (`line-clamp-2`), hover lift + slight image zoom, ring/shadow; the link href is the full image so it still works without JavaScript. Native `<dialog>` photo viewer: full image (`object-contain`, max 70vh), caption bar, "1 / 6" counter, 44px close/previous/next buttons with inline SVG icons, arrow-key navigation, backdrop click and Esc close, previous/next wrap around
- **Home preview (`templates/public/school_home.html`):** "Life at school" tiles use the same uniform 4:3 card, caption overlay, lazy loading and hover zoom; each tile links to `<gallery>#photo-<pk>` so the full gallery opens with that photo's viewer shown (hashchange handled too)
- **Tests (4 new, `apps/website/test_gallery.py`):** uniform tiles carry image/full URL/caption data, one dialog with all viewer controls, count wording; home tiles link to the photo hash and have no viewer script; empty gallery has no viewer; captions with quotes/ampersands are escaped inside `data-caption`
- **Checks:** CSS rebuilt (Tailwind generated `bg-linear-to-t`, `line-clamp-2`, `backdrop:bg-slate-950/85`, `w-[min(96vw,72rem)]`, `max-h-[70vh]`, `scale-[1.04]`), `manage.py check` clean, `makemigrations --check` no changes, full suite **827 passed** (823 + 4)
- **Files:** `templates/public/gallery.html`, `templates/public/school_home.html`, `apps/website/test_gallery.py`, `static/css/output.css`
- **Commit:** `feat: redesigned public photo gallery with uniform tiles and photo viewer`
- **Note:** public site has no Alpine.js bundle, so the viewer is small vanilla JS inline in the gallery template (same pattern as the manager upload page). Without JS the tiles open the full image directly

### T21c: school news manager and public news pages (2026-12-17, 823 passed)
- **Why:** T21c of the agreed split — the design canvas shows a "Latest news" list (title + date) on the public home page and a "News" nav link. Owner chose: **one news page showing full text** (home preview links to `#post-<pk>` anchors; no per-post detail route) and **new posts go live immediately, untick to hide** (same behaviour as gallery photos)
- **Model (`apps/website/models.py`):** `NewsPost(ValidatedSchoolModel)` — `title` (200, required), `body` (required text), `is_published` (default True), timestamps, ordering `-created_at, -pk`, index `(school, is_published)`; migration `website.0002_newspost` applied locally. Hidden posts stay in the manager (hide, never delete)
- **Services (`apps/website/services.py`):**
  - `create_news_post(request, *, title, body, is_published=True)` — manager role, school from `request.school`, strips title/body, refuses blank title ("Give the news post a title.") or body ("Write the news post before saving it."), audit `website.news_post_created` with `title`, `is_published` and target = the post
  - `update_news_post(request, post, *, title, body, is_published)` — manager role + `ensure_owned`, same blank checks, saves only when changed, returns changed fields, audit `website.news_post_updated` with `fields`
- **Manager:** `/website/news/` (`website:news`, list with "On website"/"Hidden" chips and Edit links, empty state, links to Page settings / Photo gallery / View public page), `/website/news/new/` (`website:news_create`, "Show on the public website" ticked by default), `/website/news/<int:pk>/edit/` (`website:news_edit`, other school's post or non-numeric id 404). `NewsPostForm` = title ("Headline"), body ("News text", 8-row textarea), is_published. Messages: "News post added." / "News post added. It is hidden from the public page." / "News post updated." / "Nothing changed." The Website settings and gallery pages gained a "School news" button
- **Public:** `selectors.public_news(school)` (published only, newest first), `NEWS_HOME_LIMIT = 3`, new `public_shell_context(school)` shared by all public pages (school, programmes, has_gallery, has_news, has_contact) so the gallery/news pages no longer duplicate it. Home shows "Latest news" when published posts exist: newest 3 titles + dates, each linking to the post on the news page, plus "All news"; `templates/public/_header.html` adds a **News** nav link only when published posts exist. New `/schools/<slug>/news/` (`public:news`, `@require_safe`, active school only) lists every published post in full (title, date, body through `linebreaks`, `#post-<pk>` anchors) or "No news yet"
- **Tests (38 new, `apps/website/test_news.py`):** model school scoping; home hides section/nav link when no published posts; home shows only the 3 newest published posts (titles + dates, no body, hidden/other school absent, newest-first order, anchors, "All news"); full news page lists every published post with body, date and anchor; title/body escaping and paragraph linebreaks on both public pages; empty news page; unknown/inactive 404; POST 405; `.localhost` subdomain `/news/`; header cross-links between home/news/gallery; anonymous redirect and teacher/bursar/parent/student 403 on list/create/edit (nothing created or changed, no audit); owner and admin allowed; manager chips and edit links; settings/gallery link to news; create form defaults to published; owner creates a published post (trimmed, live on both public pages, audit metadata); admin creates a hidden post (message, hidden on public pages, audit); blank/spaces-only title or body refused by the form; title >200 refused; posts created only in the actor's school; edit page prefilled; edit + hide removes the post from both public pages and audits `fields`; republishing; unchanged edit says "Nothing changed." with no audit; editing to a blank title refused with nothing changed; other school's post by ID 404 on GET/POST; non-numeric id 404; service-level role, tenant, blank-text and request-school checks
- **Checks:** `manage.py check` clean, `makemigrations --check --dry-run` no changes, CSS rebuilt, full suite **823 passed** (785 + 38). Migration `website.0002` applied to local dev DB
- **Files:** `apps/website/{models,services,forms,selectors,views,urls,public_urls}.py`, `apps/website/migrations/0002_newspost.py` (new), `apps/website/test_news.py` (new), `templates/public/{_header,school_home,news}.html`, `templates/website/{news,news_form,settings,gallery}.html`, `static/css/output.css`
- **Commit:** `feat: school news manager and public news pages (T21c)`
- **Not built yet:** T21d admissions info page. Owner has not verified T21b/T21c in the browser yet

### T21b fix: the "Upload photos" button now opens the file picker (2026-12-17, 785 passed)
- **Owner report:** "when i click on upload photo it doest not work". Root cause: the page-header "Upload photos" action was a plain `<a href="#upload">` anchor (only scrolled to the already-visible form) and the file input was a small native control, so clicking the main button appeared to do nothing. The server upload itself was fine (all upload tests passed)
- **Fix (`templates/website/gallery.html`):** the whole dashed drop zone is now a `<label for="id_photos">` that opens the picker; the header "Upload photos" link calls `input.click()`; the file input is `sr-only` with `data-photo-input`, so the existing base.html delegated `change` listener submits the form as soon as files are chosen; drag-and-drop sets `input.files` and submits. Kept a visible submit button as fallback and the text "Choosing files starts the upload straight away."
- **Test (1 new):** `test_gallery_upload_controls_open_the_picker_and_auto_submit` asserts the label/input wiring, `multiple`, `data-photo-input` and the header link
- **Checks:** CSS rebuilt, full suite **785 passed** (784 + 1)
- **Files:** `templates/website/gallery.html`, `apps/website/test_gallery.py`, `static/css/output.css`
- **Commit:** `fix: gallery upload button opens the file picker`

### T21b: school photo gallery manager and public gallery pages (2026-12-17, 784 passed)
- **Why:** T21b of the agreed split; design reference `Gallery manager.png` (upload box, amber parental-permission warning, grid with "On website"/"Hidden" chips and Edit) and the "Life at school" section on `School public home page.png`
- **Model:** new `apps/website/models.py::GalleryPhoto(ValidatedSchoolModel)` — `image` (`upload_to=gallery_photo_path`, `validate_photo_size`), `caption` (200, blank), `is_published` (default True), timestamps, ordering `-created_at, -pk`, index `(school, is_published)`; migration `website.0001_initial` applied locally. Hidden photos stay in the manager (never deleted)
- **Photos:** `apps/core/photos.py::gallery_photo_path` → `photos/website/gallery/YYYY/MM/<uuid>.jpg`; same `read_photo(..., max_side=WEBSITE_PHOTO_MAX_SIDE)` rules (2 MB cap, Pillow-verified bytes, JPEG ≤1600 px, fresh name per upload)
- **Services (`apps/website/services.py`):** `add_gallery_photos(request, uploads, *, caption="")` — manager role, school from `request.school`, refuses empty list, validates **every** file before storing any (one bad file rejects the whole batch), creates all photos, one audit entry `website.gallery_photos_added` with `count` and `photo_ids`; `update_gallery_photo(request, photo, *, caption, is_published)` — manager role + `ensure_owned`, strips caption, saves only when changed, audit `website.gallery_photo_updated` with `fields`
- **Manager views/routes:** `/website/gallery/` (`website:gallery`, manager-only; POST handles `request.FILES.getlist("photos")`, errors shown as messages) and `/website/gallery/<int:pk>/edit/` (`website:gallery_edit`, manager-only; `get_for_school_or_404` so another school's photo or a non-numeric id is 404). `GalleryPhotoForm` = caption + "Show on the public website"
- **Public:** `selectors.public_gallery(school)` (published only, newest first), home context gains `gallery` (first 6) + `has_gallery`; home shows "Life at school" preview with "View full gallery" and the parental-permission note, and the shared header `templates/public/_header.html` adds a **Gallery** nav link only when published photos exist; new `/schools/<slug>/gallery/` (`public:gallery`, `@require_safe`, active school only) lists every published photo. Captions are auto-escaped
- **Templates:** `templates/website/gallery.html` (upload form, warning banner, photo grid, empty state), `templates/website/gallery_edit.html` (preview + form), `templates/website/settings.html` gained a "Photo gallery" button; `templates/public/_header.html` extracted so home and gallery share the header
- **Tests (39 new, `apps/website/test_gallery.py`):** model school scoping; home hides gallery section/nav link when empty; published-only on home and full gallery; other school's photo never shown; 6-photo home cap vs all on full gallery; caption escaping; empty gallery page; unknown/inactive 404; POST 405; `.localhost` subdomain `/gallery/`; manager page anonymous redirect + teacher/bursar/parent/student 403 on list/upload/edit + owner/admin allowed; single upload resized to 1600×800 JPEG + audit metadata; PNG batch upload with distinct file names; no file / text-named-jpg / >2 MB / mixed batch refusals create nothing and audit nothing; uploads scoped to actor's school; edit caption + hide removes from both public pages; re-publish; unchanged edit says "Nothing changed." and writes no audit; other school's photo by ID 404; non-numeric id 404; service-level role/tenant/empty-list/request-school checks
- **Checks:** `manage.py check` clean, `makemigrations --check --dry-run` no changes, CSS rebuilt (`aspect-[4/3]`, amber warning classes), full suite **784 passed** (745 + 39)
- **Files:** `apps/core/photos.py`, `apps/website/{models,forms,services,selectors,views,urls,public_urls}.py`, `apps/website/migrations/0001_initial.py` (new), `apps/website/test_gallery.py` (new), `templates/public/{_header,school_home,gallery}.html`, `templates/website/{gallery,gallery_edit,settings}.html`, `static/css/output.css`
- **Commit:** `85cf09f feat: school photo gallery manager and public gallery pages (T21b)`
- **Not built yet:** T21c news (`NewsPost` + public-only manager), T21d admissions info page. Owner has not verified T21b in the browser yet

### T21a: school public home page foundation (2026-12-17, 745 passed)
- **Why:** owner approved starting T21 ("yeas do it") with the agreed scope: public pages at `/schools/<slug>/` now (works localhost + Render), subdomain-ready via `PUBLIC_BASE_DOMAIN` with no domain purchase yet; "Apply now" will lead to public admissions info (T21d, no online form yet); News will come from a new `NewsPost` model with a public-only manager (T21c); real data only, empty sections hidden
- **`School` public fields** (`apps/schools/models.py`, migration `schools.0004_school_about_school_about_photo_school_founded_year_and_more.py`): `headline` (200, blank), `tagline` (255, blank), `about` (text, blank), `founded_year` (null/blank), `hero_photo` and `about_photo` (`ImageField`, blank, `validate_photo_size`, `upload_to` helpers). Migration applied locally
- **Shared photo rules stay in one place** (`apps/core/photos.py`): `read_photo(upload, *, max_side=MAX_PHOTO_SIDE)` now takes a max side; `WEBSITE_PHOTO_MAX_SIDE = 1600` for hero/about pictures while profile/pupil photos keep 512 px; `school_hero_photo_path` → `photos/website/hero/...`, `school_about_photo_path` → `photos/website/about/...`. Same 2 MB cap, Pillow-verified bytes, JPEG re-encode, fresh UUID per upload
- **New app `apps/website`**:
  - `selectors.py`: `public_school(slug)` resolves only `is_active=True` schools (missing/inactive → 404); `public_stats` counts real active students, active teacher memberships and active classes for that school only; `public_programmes` lists active levels that have active classes with their class range ("Primary 1 to Primary 6"); `public_home_context` adds the current session and `has_contact`
  - `services.py`: `update_website_settings(request, *, fields, hero_photo=None, about_photo=None)` requires `MANAGE_STRUCTURE_ROLES`, takes the school from `request.school`, validates both photos before storing either, strips text, returns changed fields (empty when unchanged), writes one `website.settings_updated` audit entry with `fields=<changed>` inside the same transaction
  - `forms.py`: `WebsiteSettingsForm` for headline, tagline, about, hero_photo, about_photo, motto, founded_year (min 1800, never a future year), address, phone, email (EmailField)
  - `views.py`: `school_home` (`@require_safe`, public); `settings_page` (`@manager_only`, multipart form bound to `request.POST` and `request.FILES`, messages "Website page updated." / "Nothing changed.", shows `public_url`)
  - `middleware.py`: `PublicSubdomainMiddleware` rewrites `<slug>.<PUBLIC_BASE_DOMAIN>` (and `<slug>.localhost` only when `DEBUG`) to `/schools/<slug>/...`; reserved subdomains (`www`, `admin`, `api`, `app`, `static`, `media`, `assets`, `health`, `mail`, `dashboard`) and nested labels are ignored; `KEEP_PREFIXES` (`/static/`, `/media/`, `/admin/`, `/accounts/`, `/api/`, `/health/`, `/schools/`, `/website/`) keep platform routes working on a school subdomain and prevent double rewriting
  - `urls.py` (`website`, `/website/` → `website:settings`), `public_urls.py` (`public`, `/schools/<slug>/` → `public:home`)
- **Wiring:** `"apps.website"` in `INSTALLED_APPS`; middleware after `CommonMiddleware`; `PUBLIC_BASE_DOMAIN` setting (default empty) + `.env.example` comment; `config/urls.py` includes; development `ALLOWED_HOSTS` adds `.localhost`; navigation adds `("Website", "website:settings", MANAGERS)` after Audit log
- **Templates:** `templates/public/base.html` (standalone public shell, no app sidebar/login chrome), `templates/public/school_home.html` (hero with motto/headline/tagline + optional hero photo, four real stat cards with Founded conditional, About with optional photo, Programmes cards with "Admissions open", admissions band using current session or contact wording, Contact card with tel/mailto, footer "Powered by Skulmark"; Gallery/News intentionally absent until T21b/c), `templates/website/settings.html` (current photo previews, multipart form, "View public page" action)
- **Tests (46 new):**
  - `apps/website/test_public.py`: public render content, real isolated stats (ignores inactive pupils/teachers and other school), programmes from levels/classes, admissions wording with and without a current session, empty sections hidden, uploaded photos shown, 404 unknown/inactive, POST 405, logged-in other-school visitor sees only public page; middleware tests for `<slug>.localhost` (with `DEBUG=True`), inactive/unknown/reserved subdomains, login + health keep working, no double rewrite, configured `PUBLIC_BASE_DOMAIN` nested/www/path cases (with `DEBUG=False`), and `.localhost` disabled when `DEBUG=False`
  - `apps/website/test_settings.py`: anonymous redirect, non-manager roles 403 on GET/POST, owner/admin save + audit metadata, nav link only for managers, prefilled values + public link, full text save + audit, unchanged posts say "Nothing changed." and write no audit, fields cleared hide sections, future/too-old/non-numeric founded year refused, earliest/current year accepted, invalid email/long text refused, hero JPEG resized to 1600×800 with fresh name on replace, PNG about re-encoded JPEG, both photos in one post, text-named-jpg refused with "Hero photo: ..." and nothing saved, >2 MB refused before service, bad about photo leaves valid hero unstored/existing photo untouched, cross-school isolation (GET/POST/audit), teacher refused at service level, service updates only `request.school`
  - **Test-environment note:** Django's test runner forces `settings.DEBUG = False`, so `.localhost` subdomain tests must use `@override_settings(DEBUG=True)`. Two bugs caught while testing: the settings view initially forgot to pass `request.FILES` to the form (uploads were silently ignored) — fixed; and this DEBUG behaviour
- **Checks:** `manage.py check` clean, `makemigrations --check --dry-run` no changes, CSS rebuilt with standalone Tailwind, full suite **745 passed** (699 + 46). Migration `schools.0004` applied to local dev DB
- **Files:** `apps/core/photos.py`, `apps/schools/models.py`, `apps/schools/migrations/0004_...py` (new), `apps/website/*` (new app), `config/settings/base.py`, `config/settings/development.py`, `config/urls.py`, `apps/core/navigation.py`, `.env.example`, `templates/public/base.html`, `templates/public/school_home.html`, `templates/website/settings.html` (all new), `static/css/output.css`
- **Commit:** `5553a80 feat: school public home page foundation with website settings (T21a)`
- **Not built yet (agreed):** T21b gallery, T21c news (`NewsPost` + public-only manager), T21d public admissions info page ("Apply now" currently scrolls to the on-page admissions band). **Owner verified T21a in the browser on 2026-12-17** ("it work well")

### T20c: pupil photo badge on the attendance register (2026-12-16, 699 passed)
- **Why:** T20b's only badge lived on `students:detail`, which is `@manager_only`, so the form-teacher photo permission the owner chose was enforced but unreachable. The owner said to resume from the paused state, so the recorded plan was built: the **attendance register** is where form teachers already work
- **One rule, asked once per class.** `apps/students/services.py` now has `ensure_photo_permission(request, school_class, section=None, session=None)` — owner/admin any pupil, a teacher only as form teacher of that class/section in the **current** session (a subject teacher is not enough). `ensure_can_set_student_photo`, `can_set_student_photo` and the new `can_set_photos_for_class` all delegate to it, so the page and the upload cannot disagree. The register view calls `can_set_photos_for_class(request, register.school_class, register.section)` once per page — asking per pupil would have been one or two queries per name. Still an affordance only: `set_student_photo` re-checks on every upload
- **Safe return after upload.** `students:photo` used to always redirect to `students:detail` (a 403 for a teacher). It now reads an optional `next` field and accepts it only if `url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure())` agrees (same pattern as `accounts/views.py:72`); otherwise it falls back to the pupil page. `templates/components/avatar.html` gained an optional `next_url` hidden input and `shrink-0` on the wrapper
- **Register template:** each line's left block is now `flex items-center gap-3` with the shared avatar (`h-11 w-11`). With permission the component gets `photo_url=students:photo` and `next_url=request.get_full_path` (the pen badge); without permission the avatar shows the photo or initials read-only. The avatar form sits **outside** the mark-attendance form, so forms never nest. `Student.initials` property added (`students/models.py`, no migration) and used by both the register and `students:detail`
- **Tests (12 new, `apps/attendance/test_register_photos.py`):** form teacher sees the badge (form action + `next` field); owner sees it; plain teacher, another section's form teacher, and a school with no current session do **not**; form teacher uploads from the register and lands back on it with "Photo updated." + audit row + photo saved; failed upload returns to the register with "Choose a photo first."; off-site / protocol-relative / `javascript:` / backslash `next` values are ignored and fall back to the pupil page; a non-form teacher cannot upload even when he sends a register `next` (403, no photo). Note for future tests: `data-photo-input` appears in every page via the `base.html` script, so assert on the pupil's upload URL, not that string
- **Checks:** `manage.py check` clean, `makemigrations --check` no changes, CSS rebuilt, full suite **699 passed** (687 + 12)
- **Files:** `apps/students/services.py`, `apps/students/models.py`, `apps/students/views.py`, `apps/attendance/views.py`, `apps/attendance/test_register_photos.py` (new), `templates/attendance/register.html`, `templates/components/avatar.html`, `static/css/output.css`
- **Commit:** `87dc79e feat: pupil photo pen badge on the attendance register`
- **Known small risk:** a form teacher can set a photo only while a register exists/opens for a class they are form teacher of now; that is the intended path and requires no new page. **Owner verified the register badge in the browser on 2026-12-16** ("i see that on attendance and it work")

### Session checkpoint (2026-12-16, docs only)
- Session ended right after T20. Added the **Resume point** section near the top of this file: what is done, what the owner must verify in the browser, the two decisions waiting on the owner (attendance-register badge for class teachers; the uncommitted `templates/accounts/login.html`), the next build task (T21) and the exact state to trust (`687 passed`, clean `check`, no pending migrations, `main` 7 commits ahead of `origin/main`)
- No code changed, no tests re-run. Fixed the broken `## Task boardStatuses:` heading while editing that area
- Last code commits: `71fb56b` (T20b UI), `50ab3f7` (T20b docs), `0329464` (T20a), `5b513c2` (T20a docs)

### T20b: profile page and pen-badge photo upload UI (2026-12-15, 687 passed)
- **Profile page** `/accounts/profile/` (`accounts:profile`, any member): picture, name, `@username`, role and school, plus the email/phone the school holds. `templates/accounts/profile.html`
- **Own-photo upload** `POST /accounts/profile/photo/` (`accounts:photo`), `@membership_required @require_POST`; catches `ValidationError` and shows the service's wording as a message. Nothing about the actor comes from the request body
- **Reusable pen badge**: `templates/components/avatar.html` takes `person`, `name`, `initials`, optional `photo_url` and `avatar_class`. Photo or initials; the badge is a `<label>` over a hidden file input, so it works without JavaScript for the click, and one delegated `change` listener in `base.html` submits the form as soon as a file is chosen (no forgotten Save button)
- **Pupil page**: avatar added to the action row of `students:detail`; badge appears only when `can_set_student_photo()` says yes. New `POST /students/<pk>/photo/` (`students:photo`) with a coarse `@role_required(owner, admin, teacher)` gate, then the service's fine-grained rule; another school gets 404, a parent/bursar 403, anonymous a login redirect
- `apps/students/views.py` puts `can_set_photo`, `initials` and `photo_url` in the context. `can_set_student_photo()` is documented as an **affordance only** — the upload always re-checks
- **"My profile" link** added beside Log out in both sidebars of `base.html`
- **Media serving, development only**: `MEDIA_URL` became absolute (`/media/`) and `config/urls.py` adds `static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` **inside `if settings.DEBUG`**. Before this, a photo's relative URL broke on nested pages. In production nothing changes: files live in the private B2 bucket and Django hands out 1-hour signed URLs; documents are still only downloadable through their permission-checked view. Verified locally: `/media/photos/.../smoke.txt` → 200 with the right bytes
- Tests (20 new): profile requires login / teacher 200 / no-school 403; upload saves + audits + confirms; no file → "Choose a photo first."; a text file named `.jpg` refused; GET on the upload URL → 405; an upload never touches another member; pupil page shows the badge for the owner; parent cannot open the page at all; owner upload works; parent 403; other school 404; form teacher (with `ClassTeacher` row) allowed; teacher without the assignment 403; bursar 403; anonymous redirected to login; pupil GET on the upload URL 405; no file message
- Checks: `manage.py check` clean, `makemigrations --check` no changes, CSS rebuilt, full suite **687 passed** (667 + 20)
- Files: `templates/accounts/profile.html` (new), `templates/components/avatar.html` (new), `apps/accounts/{urls,views,test_profile_views}.py`, `apps/students/{urls,views,services,test_photo_views}.py`, `templates/base.html`, `templates/students/student_detail.html`, `config/settings/base.py`, `config/urls.py`, `static/css/output.css`
- Commit: `71fb56b feat: profile page and pen-badge photo upload for members and pupils`
- **Known gap, owner must decide:** `students:detail` is `@manager_only`, so the form-teacher permission has no page of its own. Proposed next step: put the same avatar + badge on the **attendance register**, where form teachers already work

### T20a: profile photo fields, server-side photo checks, form-teacher rule (2026-12-15, 667 passed)
- Owner decision this session: **owner/admin plus the class teacher** may set a pupil's photo; parents do not get an upload path yet
- No new package needed: **Pillow was already installed** (`pillow==13.0.0`, pulled in by WeasyPrint), so an `ImageField` costs nothing
- Model: `User.photo` and `Student.photo` (`ImageField`, `blank=True`, dated `upload_to`), migrations `accounts.0004_user_photo`, `students.0002_student_photo`. Both columns are added with an empty default, so the live database needs no data step — the next Render deploy applies them in `start.sh`
- `apps/core/photos.py` holds the checks in one place: **2 MB cap**, the bytes are **opened by Pillow** (a text file named `.jpg` is refused), only JPEG/PNG/WebP accepted, and every upload is **re-encoded to JPEG with the longest side ≤512 px**. A 4 MP phone photo becomes tens of KB, which matters because media lands in the private B2 bucket
- **A fresh file name per upload** (`uuid4`) instead of overwriting: overwriting would leave the old face cached under the same URL
- `apps/classes/selectors.py::is_form_teacher` now answers "is this membership the form teacher of this class/section this session", mirroring the rule attendance uses for the register. Attendance keeps its own copy for now — recorded as debt rather than refactored mid-task
- Services follow the house pattern (`request`, role check, `ensure_owned`, audit in the same transaction):
  - `accounts.services.set_own_photo(request, upload)` takes **no user id at all** — the actor comes from `request.user`, so another person's photo cannot be targeted
  - `students.services.set_student_photo(request, student, upload)` — office or form teacher; a section-level assignment does **not** reach another section; a teacher with no current session is refused
- Audit actions: `accounts.photo_changed`, `students.photo_changed`
- Tests (15): own-photo happy path + resize ≤512, new name on replace, 2 MB refusal, text-file-named-.jpg refusal, PNG stored as JPEG, "only the actor changes", no-school refusal; pupil photo by owner (+audit), by form teacher, refused for another class's form teacher, for a section teacher reaching across sections, for a parent, for another school's owner, for a teacher with no current session, and oversized
- Checks: `manage.py check` clean, `makemigrations --check` no changes, full suite **667 passed** (652 + 15)
- Files: `apps/core/photos.py` (new), `apps/classes/selectors.py` (new), `apps/accounts/{models,services,test_photo}.py`, `apps/students/{models,services,test_photo}.py`, two migrations, `conftest.py` (new `make_photo` fixture that builds real image bytes)
- Commit: `0329464 feat: profile photo fields with validated, resized uploads and the form-teacher rule`
- Not done yet: **T20b**, the pen-badge upload UI (templates/views), and no photo is shown anywhere yet

### T18: the nightly backup is autonomous — and the owner's network cannot reach Render (2026-12-15, no code change)
- **Closing item 1 is done, by evidence rather than by a green tick.** Read the public Actions API: **six consecutive scheduled runs, #8 → #13 (2026-12-09 → 2026-12-14), all `success`** with nobody clicking. That is the proof the previous entry said was still missing
- **B2 `backups/` holds exactly 7 objects**, so `--keep 7` rotation works: the bucket will stay at 7 and drop the oldest as new ones land. The manual/dispatch object from 12-08 is still there, as expected
- **The newest object was downloaded and parsed, not trusted from the green tick:** 553,835 bytes, **1,997 objects, 35 models** — 1 school (Five Star Model School), 11 users, 10 memberships, 74 students, 74 invoices, 4 payments, 360 scores, **628 audit rows**. The 12-09 object had 627, so the live database has been written to since then and the nightly copy is current, not a frozen snapshot
- **Runbook correction:** the runs land between **12:00 and 16:00 UTC**, not 01:00 UTC as the cron says. GitHub delays scheduled workflows under load; the schedule is still daily and unattended. `DEPLOY.md` no longer promises 02:00 Lagos
- **Blocker found while starting item 2.** From the owner's PC — shell *and* browser, independently — every request to `skulmark.onrender.com` and `dashboard.render.com` dies at the TLS handshake (~15 s, then `UNEXPECTED_EOF`), although TCP connects. Measured, not guessed:
  - both names resolve to **216.24.57.16 / 216.24.57.18**; Google DoH returns the same pair, so DNS is not poisoned or hijacked
  - `render.com` (216.24.57.1) 200, `api.render.com` (216.24.57.6 / .250) 200, github.com 200, cloudflare.com 200
  - the same failing edge IP answers with an **unrelated SNI** just as badly, so it is not the app filtering anything
  - plain `http://skulmark.onrender.com` on port 80 also times out
  - **the application is healthy.** Fetched from outside the PC: `/health/` → `{"status": "ok", "database": "ok"}`, `/accounts/login/` renders the Skulmark form, `/static/css/output.css` → 200 with the teal `--color-brand-*` tokens
  - Conclusion: the ISP/regional path to Render's edge for those hostnames, **outside the app and not fixable in code**. A phone hotspot or VPN is the way in. Item 3 needs the same, because `dashboard.render.com` is on the same dead edge
- **Second finding: the keep-alive is not doing its job.** The outside fetch was answered by Render's free-tier interstitial, whose log read `Incoming HTTP request detected … Service waking up` — the service was **asleep**. Monitor 1 (static file, every 10 min) should have prevented that. Check the UptimeRobot monitor's state and URL; until it is confirmed, every first visitor waits ~60-80 s
- **Item 4, what could be verified from here:** `manage.py check --deploy` under `config.settings.production` → no errors, only **W005 / W021** (HSTS subdomains/preload, expected until a domain exists). Ticked by evidence: "backup workflow is green and a file appears in B2 `backups/`" and "production DB contains only real data" (proven from the backup contents). Still open: HTTPS in a browser, the 5-password lockout, the Brevo reset email, the document→B2 round-trip, the report-card PDF
- Files: `PROJECT_STATE.md`, `DEPLOY.md`, `REQUIREMENTS.md`. No Python, template, migration or dependency change. Suite not re-run — nothing was run against it (last recorded **652 passed**)
- Not committed yet: this entry, pending the owner's decision on how to get back onto Render

### T18: live page is slow — measured, and answered with a free keep-alive (2026-12-09, 652 passed)
- Owner reported the live site loading slowly and asked whether UptimeRobot was needed. Measured before changing anything: `GET /health/` **80.54 s** on the first call, then **0.44 / 0.40 s**; `/accounts/login/` 0.54 / 0.24 / 0.39 s; `/` 0.32 / 0.21 / 0.22 s. **The application is not slow — the machine was asleep**
- Two independent sleep timers, both confirmed against the vendors' own docs: **Render Free** spins a service down after **15 min** with no inbound traffic and takes "about a minute" to wake (measured here at 80 s, longer than Render's figure because `start.sh` also runs `collectstatic` and `migrate`, and `migrate` must wake Neon first); **Neon Free** scales compute to zero after **5 min** idle and cannot be made always-on
- **The trap that had to be avoided:** Neo's free plan gives **100 CU-hours/project/month** (~400 h at 0.25 CU), and hitting it **suspends compute until the next billing period** — the site goes down, it does not merely slow down. Because a ping wakes Neon for 5 min, pinging `/health/` every 5 min keeps it awake 24/7 = **182 CU-hours** (91 at 10 min, 61 at 15, 30 at 30, 15 at 60). Neon's own docs name this exact mistake. So a naive "keep-alive at 5 minutes" would have taken the pilot offline mid-month
- Checked the code before choosing the ping target: `apps/schools/middleware.py:7-8` returns `None` for anonymous users **before** any query, and `WhiteNoiseMiddleware` is second in `MIDDLEWARE` — so a request for `/static/css/output.css` touches **no database and no session**, meaning it keeps Render warm at **zero Neon cost**
- Ruling (written into Decisions): UptimeRobot **Monitor 1** = static file every **10 min** (keeps the container awake, free); **Monitor 2** = `/health/` every **60 min** with a keyword check on `"status": "ok"` (proves Django + Postgres, 15 CU-hours/month, alerts on the 503). Owner set both up; next check of `/health/` from the PC returned **200 in 1.33 s**, no cold start
- Reviewed and deliberately **not** done: moving `collectstatic` from `start.sh` into the Dockerfile build. It would shave part of the 80 s, but Docker is not installed on this PC, so the image could not be built or tested locally and the failure would surface only on the live deploy. Recorded as technical debt with the reasoning, not silently dropped
- Files: `PROJECT_STATE.md` only. No code, template, migration or dependency change; suite stands at 652 passed

### T18: the nightly backup now works from GitHub (2026-12-09, 652 passed)
- Owner added the 8 repository secrets and dispatched the workflow by hand. **Run #7 (`workflow_dispatch`, `910c0ca`) finished green** — every step: checkout, Python 3.11, `pip install`, **the new secret preflight**, `python manage.py db_backup --upload --keep 7`
- That the preflight passed is itself the answer to the open question: all eight secrets are present and correctly shaped (50 / 21 / 143 / 38 / 11 / 25 / 31 / 15 characters, `DATABASE_URL` schemeless-free and without `-pooler`). The six earlier failures were simply the secrets not existing yet
- **B2 `backups/` now holds 2 objects** — the manual `20261204-222151` and the first CI-produced `school-saas-backup-20261209-001835.json` (540.5 KB, uploaded 2026-12-08T23:19:52Z)
- **The uploaded file was downloaded and validated**, not taken on trust from the green check: parses as JSON, **1,996 objects, 35 models**, 74 students, 74 invoices, 4 payments, 11 users, 1 school named **Five Star Model School**, 627 audit rows — identical shape to the 2026-12-04 object, as expected since the live DB has not changed
- Rotation is in place and now meaningful: `--keep 7` will prune to the newest 7 on each run, so the bucket will settle at 7 files once the schedule has run for a week
- No code change in this step — the deploy wiring was already correct; only `PROJECT_STATE.md` changed
- Still to prove: the **scheduled** 01:00 UTC run must produce a third object on its own, with nobody clicking. Records the same lesson as 2026-12-04: a red X on a workflow nobody opened is not a backup, and a green X without downloading the artefact is not proof either
- Suite stands at 652 passed (no code touched this step)

### T18: the nightly backup had never run — diagnosed, proven locally, made self-diagnosing (2026-12-09, 652 passed)
- **The backlog item "run the backup workflow once" turned out to be hiding a live failure, not an untested path.** Read the public Actions API: **all six** scheduled `backup` runs failed — #1 2026-12-02, #2 12-04, #3 12-05, #4 12-06, #5 12-07, #6 **12-08 11:36 UTC** — every one at the same step, `Dump and upload the database`. Checkout, Python setup and `pip install` are green in all of them, so the image and workflow file were never the problem
- B2 `backups/` still held **one** object (`school-saas-backup-20261204-222151.json`), so no nightly backup has ever existed. Runs #1–#5 predate the secrets being added (they failed on the command's own guard: `--upload needs a bucket` / `Missing upload settings: ...`). Run #6 is ambiguous — it may have started before the owner finished adding them on 2026-12-09
- **The data-loss risk was measured, not assumed.** Took a fresh dump of the live Neon DB to `%TEMP%\opencode\backup_probe`, then compared it object-by-object with the 2026-12-04 object in B2: **1,996 vs 1,996 objects, delta +0, all 35 models unchanged**. Nobody has written to the live app since the manual backup, so six failed nights cost nothing. It also proves the live site has had no logins since 2026-12-04
- **Each piece of the path then proven locally** under `config.settings.production` (with `ALLOWED_HOSTS` supplied inline, since that value lives in Render, not `.env` — `production.py:19` has no default for it): `manage.py check` clean; `db_backup --keep 7` wrote 1,996 objects / 540.5 KB from Neon; and a boto3 probe against `skulmark-medias` did PUT → LIST (probe visible) → GET (bytes match) → DELETE (bucket back to 1 object). Conclusion: the code and the `.env` credentials are sound, so the fault is in the GitHub-side secret values or names
- Why it could not simply be read from the log: the Actions **logs endpoint returns 403 anonymously**, even on a public repo — only job/step conclusions are public. Six red X's and no message is exactly why the run was never noticed
- Fix: new preflight step in `backup.yml`, placed **before** the backup, that prints the *shape* of each of the 8 secrets and never the value — `NAME ok (43 chars)` on success, `::error::NAME ...` on failure. It catches the five realistic mistakes: secret empty/unset, **the whole `.env` line pasted** (`NAME=value`), wrong length for the fixed-format keys (`SECRET_KEY` 50, B2 keyID 25, applicationKey 31), `DATABASE_URL` without `postgresql://` (the 2026-12-03 Render bug), and `DATABASE_URL` containing **`-pooler`** (PgBouncer cannot serve the dump)
- Only fixed-format keys have pinned lengths; `ALLOWED_HOSTS`, endpoint, region and bucket are shape-only on purpose, so a future custom domain or bucket move does not block the nightly backup
- **The bash block was executed for real**, extracted from the YAML and run under Git bash with values loaded from `.env` into the process only (never printed): correct values → exit 0; `AWS_SECRET_ACCESS_KEY` unset → exit 1; pooled URL → exit 1 naming `-pooler`; `BACKUP_BUCKET=skulmark-medias` pasted whole → exit 1; trailing space on `SECRET_KEY` → exit 1 (`51 chars, expected 50`)
- 6 new tests in `apps/core/test_deployment_files.py`: the preflight precedes the backup, covers all 8 names, rejects the pooled URL, refuses a whole-line value, **never echoes a secret**, and secrets arrive only through `env:` (verified: the committed blob is `i/lf`, so the `run:` block cannot pick up a CR before bash reads it)
- Files: `.github/workflows/backup.yml`, `apps/core/test_deployment_files.py`, `PROJECT_STATE.md`. No model, no migration, no dependency
- Suite **652 passed** (646 + 6); `manage.py check` clean; `makemigrations --check` no changes
- Commit: `ci: name the bad secret when the nightly backup fails`
- Still owner-only, because a `workflow_dispatch` needs a token: **Actions → backup → Run workflow**. Green means 2 objects in B2 `backups/`. Not run from the PC on purpose — a local `--upload` would add an object and destroy the "1 or 2?" signal

### T18: push, deploy green, `/health/` live at 200 (2026-12-04, 646 passed)
- Reworded the three unpushed commits to plainer, human messages using `git commit-tree` (no editor, no interactive rebase). Verified the tree hash was **byte-identical** before and after (`6bc37ae` both sides), so only the wording changed, not a line of code. Safety ref `backup-before-reword` kept until the deploy was confirmed, then deleted
- Pushed `b900c51..458c5c3` (3 commits). Render's auto-deploy did pick the commit up on its own, but **late** — `/health/` 404'd for two full polling windows (~10 minutes), which looks exactly like a failed or disabled deploy. **Lesson: a Render Free Docker build with the Pango `apt-get` step plus a queue can take well past 10 minutes; do not diagnose from a 404 alone, check Events/Logs.** The owner's build log settled it
- Build log confirmed the `start.sh` sequence works in production: `159 static files copied to '/app/staticfiles', 301 post-processed` → `Running migrations:` → gunicorn. `==> No open ports detected, continuing to scan...` is **expected and harmless** for this image, because the port only opens after `migrate` finishes
- Verified from the PC: `GET https://skulmark.onrender.com/health/` → **200 `{"status": "ok", "database": "ok"}`**. Owner confirmed the site works
- Nothing to fix in code — the 404 was deploy timing, not the route (the route resolves under production settings: `reverse('core:health')` → `/health/`)
- Files: `PROJECT_STATE.md` only. No code, no migration, no dependency. Suite stands at 646 passed
- Next: walk the live pages, Brevo email, GitHub backup secrets + one workflow run, section 8 checklist


### T18 backup chain proven: real upload to B2 + full restore drill (2026-12-04, 646 passed)
- Owner asked to work through the remaining deploy items. Backups were the riskiest, so they went first — and the code path had **never** actually run against Backblaze B2, only been unit-tested with mocks
- **Upload path, run for real** (production settings, `DATABASE_URL` = the Neon **direct** URL, `BACKUP_BUCKET=skulmark-medias`, exactly what `.github/workflows/backup.yml` supplies): `manage.py db_backup --upload --keep 7` → `Uploaded backup school-saas-backup-20261204-222151.json to bucket skulmark-medias`. Took **175 s**, most of it Neon waking from idle; well inside GitHub Actions' 6-hour limit
- **Read back from B2** with boto3: 1 object under `backups/`, 540 KB, `get_object` parses as JSON, **1,996 objects**. Model counts 1 school / 74 students / 74 invoices / 4 payments / 11 users. (1,996 vs the 1,993 copied on 2026-12-04 18:27 — the extra 3 are the owner's **live login** being audited, which is itself proof the live app writes audit rows)
- **The guard works:** running without `BACKUP_BUCKET` fails fast with `CommandError: --upload needs a bucket` instead of writing a local file and reporting success. Seen for real before setting the variable
- **Restore drill, performed rather than described.** Created a throwaway database `skulmark_restore_drill`, migrated it (53 migrations), then `loaddata` on the local backup of the live data: **`Installed 1993 object(s)` in 8 s**. Verified: 1 school (Five Star Model School), 11 users, 10 memberships, 74 students, 74 invoices, 4 payments, 360 scores, invoice spread 70 unpaid / 3 part paid / 1 paid, all four `FSS-RCPT-00x` references, `zacch` the only superuser, `zacch_owner` password hash still `pbkdf2_`. Scratch database dropped afterwards
- **Sequence trap checked, and this time it is safe:** `loaddata` resets PostgreSQL sequences itself (last_value == max_id for schools 3, users 11, memberships 13, students 76, invoices 74, payments 4, scores 360). A real `School.objects.create()` after the restore got **pk 4**, no collision. This differs from the one-off `COPY` seeding on 2026-12-04, which needed `sqlsequencereset` by hand
- **`DEPLOY.md` §7 restore drill rewritten** because the old procedure would have failed if followed literally: it ran `loaddata` against whatever database `DATABASE_URL` pointed at, which is either the live database (never) or a non-empty one (duplicate-key errors). New procedure: download from B2 → `createdb skulmark_restore_drill` → `DB_NAME=...` → migrate → loaddata → check `1 74 74 4` → drop. Both lessons above are written into the section
- WeasyPrint is imported lazily inside the results view, so `backup.yml` (which does not install Pango, unlike `tests.yml`) cannot fail on import — checked, because that would have been a silent nightly failure
- No code change, no migration, no dependency. Suite re-run after the `/health/` work: **646 passed**. Files: `DEPLOY.md`, `PROJECT_STATE.md`
- **Live backup now exists:** `s3://skulmark-medias/backups/school-saas-backup-20261204-222151.json` — the pilot's first remote backup, taken before any real parent data is entered
- Still owner-only: add the 8 repository secrets (`DEPLOY.md` §7) and run the `backup` workflow once, so the nightly schedule (01:00 UTC) is the thing that produces the next file


### T18 step 4 green + owner's first login, and a real `/health/` endpoint (2026-12-04, 646 passed)
- **The deploy is up.** Checked from the PC rather than taking it on trust: `GET /` → **200** with the real Skulmark HTML, `GET /accounts/login/` → **200** with a CSRF form field, response headers `x-render-origin-server: gunicorn`, `strict-transport-security: max-age=3600`, `Set-Cookie: csrftoken ... Secure`, `x-frame-options: DENY`. That is `config.settings.production` actually running, not a placeholder page. Owner then logged in as `zacch_owner` and confirmed it works — **step 5 done**
- **`/health/` was a genuine gap, not a false alarm.** The URL had never existed: `grep health` across the repo found only `conn_health_checks` and CI's `pg_isready`. The 404 seen on 2026-12-03 was Render's own 404 (no service); the 404 today is Django's (no route). Both read as "down" to any monitor, and the runbook had been telling the owner to use it
- New view `apps/core/views.py::health`, routed at `path("health/", ...)` in `apps/core/urls.py` (namespace `core`, `reverse("core:health") == "/health/"`). Decorators: `@never_cache` + `@require_safe` (GET and HEAD both answer; POST gets 405)
- **Design decisions:**
  - **Public, no login.** A monitor has no session, so `@login_required` would make the probe useless. It is safe to be public because the body is two words — `{"status": "ok", "database": "ok"}` — with no school data, no settings and no exception text
  - **It checks the database** (`SELECT 1` through `connection.cursor()`), because the two failures this project actually had were a malformed `DATABASE_URL` and a container that died during boot. A probe that returns 200 while Neon is unreachable is worse than no probe. DB failure → **503** `{"status": "error", "database": "error"}`
  - **The reason is logged, never returned.** `logger.exception(...)` puts the real error in Render's log for the operator; the anonymous caller only sees `"error"`. A test asserts the response body cannot contain `Connection refused`, `neon.tech`, `neondb_owner` or `host=`
- Tests `apps/core/test_health.py` (9): URL name/path, anonymous 200 + exact JSON, HEAD 200, POST 405, `Cache-Control` carries `no-store`/`no-cache`, JSON not HTML, broken connection → 503 + exact body, no leak of the failure text, and the failure is logged at ERROR on `apps.core.views`
- Checks: `manage.py check` clean (also clean under `config.settings.production` with `ALLOWED_HOSTS` supplied inline — the local `.env` does not hold `ALLOWED_HOSTS`, that value lives in the Render dashboard), `makemigrations --check` no changes. Suite **646 passed** (637 + 9). No model change, no migration, no new package
- Files: `apps/core/views.py`, `apps/core/urls.py`, `apps/core/test_health.py` (new), `PROJECT_STATE.md`
- Commit: `3631ce2 feat: add /health/ probe that also checks the database`
- **Not done on purpose:** `render.yaml` has no `healthCheckPath`. Adding it makes Render poll the probe and refuse a deploy while the DB is down — defensible, but it changes deploy behaviour, so it is the owner's call (noted in Next task)
- Owner action after the next deploy: open `https://skulmark.onrender.com/health/` and expect `{"status": "ok", "database": "ok"}`


### T18 step 4b: Five Star pilot data copied into Neon (2026-12-04, 637 passed)
- Owner chose to seed the live database from his local one so he can log in on Render with accounts he already knows, instead of creating new test accounts. The copy is filtered to **Five Star Model School (local id 3) only**; the three test schools (`Ade Ewa Academic`, `Bright Future Academy`, `T`) and their audit noise stay local
- Scope: 1 school, 11 users (10 Five Star members + superuser `zacch`), 10 memberships, 1 session, 3 periods, 6 classes, 9 sections, 11 subjects, 43 class subjects, 44 teacher assignments, 10 class teachers, 74 students + 74 class-history rows, 3 guardian links, 2 fee items + 9 prices, 74 invoices + 88 items, 4 payments, 33 attendance sessions + 279 records, 2 grade scales + 6 boundaries, 3 assessment components, 11 result sheets + 360 scores + 120 subject results, 1 timetable slot, 2 announcements, 71 notifications, 1 applicant, 626 audit rows = **1,993 rows across 33 tables**
- Deliberately not copied: `documents.Document` (2 rows — the files live in the local `media/` folder, not in B2, so the rows would 404; owner re-uploads on live), `axes.AccessLog` (143 PC device/IP rows), `accounts.OneTimeCode` / `SmsLog` (expired codes, dev log). No API tokens existed (`authtoken_token` = 0)
- **Lesson 1 — `loaddata` is unusable over this WAN.** Measured: connect 1.35 s, one `count(*)` 194 ms, one INSERT 166 ms. `loaddata` sends one INSERT per object, so 1,993 rows meant ~2,000 round trips and blew past a 10-minute timeout having written nothing (the outer transaction rolled back; Neon stayed empty). Replaced with PostgreSQL `COPY`, one stream per table: **33 round trips, 19.7 s total**
- **Lesson 2 — fixture shapes.** In Django JSON fixtures the primary key sits at `obj["pk"]`, not inside `fields` (first attempt died with `null value in column "id"`), and a ForeignKey's DB column is `field.column` (`user_id`) while its fixture key is `field.name` (`user`) — `COPY` needs both
- **Lesson 3 — sequences.** Explicit primary keys do not advance PostgreSQL sequences, so every table would have collided on its next real insert. Fixed with `sqlsequencereset` (39 statements) inside the same transaction
- **Lesson 4 — millisecond truncation.** Django's JSON serializer writes datetimes to milliseconds (`.808Z`) while PostgreSQL stores microseconds (`.808397`), so 15 tables landed a fraction of a millisecond early. Corrected with a temp-table `UPDATE ... FROM` of the exact source values (923 rows touched)
- **Verification:** md5 of `COPY (SELECT * ... ORDER BY id)` over each table's copied pk set, computed on both databases with `timezone='UTC'` — **33/33 identical, 0 different**. Plus: 10 memberships, 74 students, invoice status spread unchanged (70 unpaid / 3 part paid / 1 paid), the 4 payment references intact, `zacch` the only superuser, password hashes carried over (`pbkdf2_`), audit span 2026-10-26 → 2026-12-04 preserved, `schools_school_id_seq` at 3
- `manage.py check` clean under `config.settings.production`, and the same data reads correctly through the **pooled** URL Render uses (school, 10 members, 74 students, 74 invoices, 0 other schools)
- First backup of the live data taken immediately: `backups/school-saas-backup-20261204-182751.json` (539 KB) via `db_backup` against the direct URL. Local only for now (not uploaded to B2); `backups/` is gitignored and holds real pupil data
- **Owner decision (recorded):** the 4 payments (`FSS-RCPT-001..004`, ₦250,000 total) were test data seeded 2026-10-26 and 2026-11-16 for the bursar dashboard, and the owner chose to copy them as they are. Live therefore shows ₦250,000 collected that no parent paid, and 4 children read as settled in the parent portal. Flagged, not changed
- Files: none in the repo (throwaway scripts kept in `%TEMP%\opencode`); Neon data only. No code, template, migration or dependency change. Suite re-run this session before the copy: 637 passed
- Next: the same blocker — Render → Settings → Docker Command = `sh /app/start.sh`, then Manual Deploy; then log in as `zacch_owner` with the existing local password

### T18 step 4: Render service created; two boot errors fixed (2026-12-03, 637 passed)
- The owner created the web service from the Blueprint (`srv-dc8kg867bikc738qncd0`). Build is healthy: python:3.11-slim base, Pango/WeasyPrint system packages, pip install, non-root user, image exported — every build step green. Both failures were at container start, so nothing was wrong with the image
- **Bug 1 — `dj_database_url.UnknownSchemeError: Scheme '://' is unknown`** at `production.py:29`. An empty `DATABASE_URL` would have skipped the parse (`if DATABASE_URL:`), so the dashboard value was non-empty but had no `postgresql://` prefix (missing scheme, quotes, or a truncated paste). Local `.env` was checked without printing the secret: both URLs have `scheme=postgresql`, `DATABASE_URL` is 150 chars and contains `-pooler`. Owner re-entered the value in Render → error gone
- **Bug 2 — `manage.py collectstatic: error: unrecognized arguments: && python manage.py migrate && gunicorn ...`**. Cause: **Render's Docker Command field is NOT run through a shell**; it is executed as command + arguments, so `&&` became arguments of `collectstatic`. `$PORT` *is* substituted by Render (log showed 10000), which is what made the field look shell-like. The DEPLOY.md command had never been executed before today, so the fault was latent in the runbook, not introduced by the owner
- Fix: new `start.sh` (LF-only) holds the real sequence — `set -e`, `collectstatic`, `migrate`, then `exec gunicorn ... --bind 0.0.0.0:${PORT:-10000}` (`exec` so Gunicorn is PID 1 and gets Render's stop signals). `Dockerfile` `CMD ["sh", "/app/start.sh"]`, `render.yaml` `dockerCommand: sh /app/start.sh` (one command, no operators). `.gitattributes` pins `*.sh text eol=lf` because a CRLF checkout breaks `sh` inside the Linux container; `git ls-files --eol` confirms `i/lf w/lf` for `start.sh`
- New test file `apps/core/test_deployment_files.py` (4): start.sh exists, no CRLF, contains `set -e` / collectstatic / migrate / `exec gunicorn` / `${PORT:-10000}`; Dockerfile CMD references the script and has no `&&`; `render.yaml` has exactly one `dockerCommand: sh /app/start.sh` line and no gunicorn; `.gitattributes` keeps `*.sh` LF. These guard the exact failure seen today
- `DEPLOY.md`: section 3 step 4 rewritten to the one-command form with the "no shell" warning; troubleshooting gained three rows (`unrecognized arguments: && ...`, `UnknownSchemeError`, `start.sh: not found` = CRLF); section 9 warns that running the image locally now migrates whatever database `.env` points at (the real Neon one)
- Checks: `sh -n start.sh` clean (Git's sh), `manage.py check` no issues, `makemigrations --check` no changes. Suite **637 passed** (633 + 4). No model change, no migration, no new package. Docker is not installed on the PC, so the image itself was only proven by Render's build log
- Files: `start.sh` (new), `.gitattributes` (new), `Dockerfile`, `render.yaml`, `DEPLOY.md`, `apps/core/test_deployment_files.py` (new), `PROJECT_STATE.md`
- **Owner action before the next deploy:** Render → service → Settings → Docker Command → `sh /app/start.sh`, then Manual Deploy. Expect `collectstatic` output, then `migrate` ("No migrations to apply"), then Gunicorn booting

### Fix: `render.yaml` now declares `ADMIN_EMAILS` (2026-12-03, commit `adacb07`)
- The gap noted on 2026-12-02 is closed before step 4, so a blueprint deploy cannot end up with 500-error alerts going to nobody (`production.py` builds `ADMINS` from `ADMIN_EMAILS`, and an empty value silently means no recipient)
- Added `- key: ADMIN_EMAILS / sync: false` directly after `DEFAULT_FROM_EMAIL`, matching the `sync: false` pattern used for every other secret/owner-supplied value. `sync: false` means Render asks for the value in the dashboard and never stores it in the repo
- Blueprint now declares 21 env vars; checked the list for duplicates (none) and confirmed `.env.example` already documents `ADMIN_EMAILS`, so no doc change needed there
- No PyYAML in the venv and none added just to validate — the file was checked by reading it and by extracting every `- key:` line. Nothing in the test suite references `render.yaml` (grep), so no test covers it
- Files: `render.yaml` only. No Python, no template, no migration, no dependency; suite not re-run (last recorded 633 passed)
- Next: **step 4 Render** — create the web service and set the env vars, `ADMIN_EMAILS` included

### T18 step 3 — Backblaze B2 verified end-to-end (2026-12-03)
- Owner had already created the bucket and key; the values just were not in `.env` yet. Checked first: `.env` had no `AWS_*` lines, no `~/.aws/credentials`, no B2 CLI config, no Windows env vars. A bare HTTP probe of the bucket endpoint is useless for this (B2 answers `403 AccessDenied "Unauthenticated requests are not allowed for this api"` for real and fake bucket names alike), so only a key can prove anything
- All five lines are now in the local `.env`: bucket `skulmark-medias`, endpoint `https://s3.us-east-005.backblazeb2.com`, region `us-east-005`, keyID (25 chars) and applicationKey (31 chars) — the standard B2 lengths
- **Real test through `config.settings.production`** (throwaway script in `%TEMP%\opencode`, deliberately not added to the repo): backend `storages.backends.s3.S3Storage`, DEBUG False. WRITE ok (`t18-b2-check/<stamp>.txt`), EXISTS true, signed URL host `s3.us-east-005.backblazeb2.com` path `/skulmark-medias/...` with `X-Amz-Signature`, HTTP download bytes match, boto3 read bytes match, DELETE ok and object gone
- **Privacy check:** the same object with the query string stripped returns **HTTP 401**, the signed URL returns 200 → the bucket really is private, which is what documents and report cards require. Test object deleted afterwards, bucket left empty
- Checksum concern from the T18 build is settled in practice: the `client_config` `request_checksum_calculation="when_required"` setting is accepted by B2, no `x-amz-checksum` rejection
- Files: `.env` only (gitignored, never committed). No code, template, migration or dependency change; suite not re-run (last recorded 633 passed)
- Next: **step 4 Render** — `render.yaml` was still missing `ADMIN_EMAILS`; fixed in commit `adacb07` (see the entry above)

### T18 step-by-step deploy: Neon verified, schema migrated — next is B2 (2026-12-03)
- Owner asked to resume T18 slowly, one provider at a time. Re-verified the code side before touching anything: `manage.py check` clean under `config.settings.production`, `check --deploy` only W005/W021, `makemigrations --check` no changes, tree clean at `ee4007e` = `origin/main`, `.venv` Python 3.11.8, deploy deps pinned (gunicorn 23.0.0, whitenoise 6.11.0, dj-database-url 3.0.1, django-storages 1.14.6, boto3 1.40.76)
- `https://skulmark.onrender.com` still returns Render's own 404 (both `/` and `/health/`), so no web service exists yet — expected, Render is step 4
- **Step 1 Neon — done:** both strings now live in the local `.env` (gitignored, temporary): `DATABASE_URL` = pooled host (contains `-pooler`, for Render), `DATABASE_URL_DIRECT` = direct host (migrations + backups). Both connect with `sslmode=require`. Project `ep-quiet-king-bg0gsh5y` (eu-central-1), database `neondb`, role `neondb_owner`, PostgreSQL 18.7. First attempt had the pooled string in both variables; fixed by deleting `-pooler` from the host
- **Step 2 Neon schema — done:** `manage.py migrate` run from the PC with `DATABASE_URL` temporarily pointed at the direct URL. 53 migrations applied, 0 unapplied, 50 tables created. Database was empty before (0 user tables), so this is a clean first migration; Render's boot migrate will now be a no-op and there is no migration race. No demo data was copied
- Verification helpers were throwaway scripts in `%TEMP%\opencode` (masked host, `SELECT 1`, table list) — deliberately not added to the repo
- **Next: step 3 Backblaze B2** — bucket `skulmark-medias` (private, encryption on, object lock off, region `us-east-005`), app key `skulmark-render` (bucket-only, Read and Write), then the five `AWS_*` lines in `.env` and a real write/read/delete test through the production storage config
- Gap noted for step 4: `render.yaml` does not declare `ADMIN_EMAILS`, so deploying from the blueprint would leave 500-alert email empty. Add it with `sync: false` before creating the service
- Files: `PROJECT_STATE.md` only. No code, no template, no migration, no new dependency; suite not re-run (last recorded 633 passed)
- Housekeeping: `.env` now holds temporary deployment secrets (Neon pooled + direct URLs). It is gitignored and must stay local; never commit it and never paste the values into chat or screenshots

### T18 deployment build committed — provider accounts and first deploy remain (2026-12-01, 633 passed)
- Found the T18 code work uncommitted in the tree (spec v3: B2 replaced R2, Brevo replaced Resend). Reviewed every file, then verified it end to end before committing
- Production settings: `STATIC_ROOT` + WhiteNoise `CompressedStaticFilesStorage`; `DATABASE_URL` (Neon pooled) with `DISABLE_SERVER_SIDE_CURSORS=True` and `CONN_MAX_AGE=0`; B2 media storage via `django-storages[s3]` (private ACL, signed URLs, checksums only when required); Brevo HTTPS email backend (`apps/core/email_backends.py`) because Render Free blocks outbound SMTP; `AXES_IPWARE_PROXY_COUNT=1` behind Render's proxy; `ADMINS` from `ADMIN_EMAILS`; HSTS 3600 to start
- SMS: `SMS_BACKEND=console|termii` in `apps/accounts/channels.py`; Termii uses stdlib `urllib` (no new HTTP package), raises `SmsDeliveryError`, and never logs the code at INFO in production. Activation view now shows a friendly "ask the office for a temporary password" message on delivery failure
- Backups: `db_backup --upload --keep 7` writes to B2 `backups/`, removes the local copy only after a successful upload; `.github/workflows/backup.yml` runs daily 01:00 UTC (02:00 Lagos) + manual dispatch
- **Bug found and fixed this session:** `TERMII_API_KEY` and `TERMII_SENDER_ID` were read by `channels.py` but never defined in settings, so `SMS_BACKEND=termii` would have crashed with `AttributeError` on the first real SMS. Added both to `base.py` (default empty) and a fail-fast `ImproperlyConfigured` in `production.py` when `termii` is selected without them — 3 new tests (production picks up the env values; production refuses missing credentials; dev defaults are empty)
- Local production smoke test (run from the PC, `DJANGO_SETTINGS_MODULE=config.settings.production`): `check` clean; `check --deploy` only W005/W021 (HSTS subdomains/preload, deliberate until a domain exists); `collectstatic` 301 post-processed; `migrate` no migrations to apply; `makemigrations --check` no changes
- Suite **633 passed** (was 630 + 3 new). No model changes, no migrations
- Files: `config/settings/{base,production}.py`, `apps/accounts/{channels,views,test_sms}.py`, `apps/core/{email_backends,test_email_backend,test_backup_upload,test_deployment_settings}.py`, `apps/core/management/commands/db_backup.py`, `Dockerfile`, `.dockerignore`, `render.yaml`, `.github/workflows/{tests,backup}.yml`, `DEPLOY.md`, `.env.example`, `requirements.txt` (gunicorn, whitenoise, dj-database-url, django-storages, boto3), `specs/T18_DEPLOY_SPEC.md`
- Commit: `8adf5ce feat: T18 deployment - Render Docker, Neon, B2 storage, Brevo email, Termii SMS`
- Owner approved two follow-ups the same day: the stale `requirements/` folder was deleted (commit `d3f40cc`; nothing referenced it — CI and the Dockerfile use the root `requirements.txt`), and `main` was pushed to GitHub (`origin/main` now at `d3f40cc`, 13 commits)
- Still open: provider accounts (Neon, B2, Render, Brevo), first deploy, first DB setup from the PC, DEPLOY.md section 8 checklist

### T18 deployment spec v2 — Neon + Render Free, no monthly bill (2026-11-26, docs only)
- Owner rejected the paid plan: **Neon Free for PostgreSQL + Render Free web service**, no Render Postgres (its free tier is deleted after 30 days)
- Spec rewritten as v2: Render Free Docker web service (WeasyPrint needs pango), Neon pooled `DATABASE_URL` with `DISABLE_SERVER_SIDE_CURSORS=True` and `CONN_MAX_AGE=0`, R2 for media, **GitHub Actions scheduled workflow for nightly backups** (Render cron jobs are not free), migrations run at container start (`preDeployCommand` is paid)
- Free-tier limits recorded honestly: 15-minute idle spin-down with ~1 minute cold start, 750 instance hours/month, Neon 100 CU-hours + 1 GB per project, ephemeral disk, possible throttling of outbound-heavy free services
- Costs that remain: Termii SMS per code (~₦4–7) — can stay on `console` and use the T7d temporary-password flow at ₦0; email needs either a bought domain (Resend) or a single-sender provider (Brevo Free) until then
- Docs only; no code touched; no migrations; suite not re-run (last run 604 passed)

### T18 deployment spec written — awaiting owner approval (2026-11-26, docs only)
- Owner confirmed the agreed order (T18 hosting → T20 → T21 → final UI pass) and approved all five deployment choices: **Termii** SMS, **Resend** email, **Cloudflare R2** file storage, **R2** for backups, **Render URL first** (custom domain later)
- Wrote `specs/T18_DEPLOY_SPEC.md`: settings changes (WhiteNoise, `STATIC_ROOT`, `DATABASE_URL`, R2 storage, axes proxy settings), Termii sender behind an `SMS_BACKEND` switch, `db_backup --upload` with remote rotation, Dockerfile + `render.yaml` + `DEPLOY.md`, env-var table, tests, acceptance checklist, costs and risks
- Two decisions still open in the spec: (a) keep pytest inside the single root `requirements.txt` (recommended) or split files; (b) delete the stale `requirements/` folder (recommended) or keep it
- Honest constraints recorded: Render free Postgres is deleted after 30 days (paid ~$6/mo), free web service sleeps (Starter ~$7/mo), WeasyPrint needs pango so the service runs from a Dockerfile, Resend needs the domain verified, Termii sender ID needs approval, and the dev demo data must not go live
- Docs only, no code touched; no migrations; suite not re-run (last run 604 passed)

### Brand name: Skulmark chosen and applied (2026-11-26, 604 passed)
- Owner asked for a product name. I checked 20+ candidates against the `.com` registry (RDAP) and the web. "Eduvello" was rejected: it is one letter from **Eduvella**, a live Nigerian K-12 school SaaS (eduvella.com), and `eduvello.com` is already registered (2026-07-19, parked at a Hungarian host); Edvello, EdVela, Evella and Eduvello Publishing also exist
- Five names were free and conflict-free: **Skulmark**, Skulary, Skulville, Pupilledger, Skulroom. Owner chose **Skulmark** ("school + marks", the results parents care about)
- Applied: replaced the placeholder "School Platform" with **Skulmark** in all 5 places in `templates/base.html` (title default, drawer brand, phone top bar, desktop sidebar, non-member/login header). No other file in the repo contained the placeholder
- Domain status at check time: `skulmark.com` and `skulmark.app` unregistered (owner must buy them today). `.ng` / `.com.ng` UNVERIFIED — the Nigerian registry lookup service was down; check at a registrar. Trademark clearance not done (needs the Nigerian Trademarks Registry, not the web)
- CSS rebuilt; `pytest -q` **604 passed**; no models, no migrations
- Commit: `chore: brand name Skulmark replaces School Platform placeholder`

### Docs: requirements checklist aligned with the verified board (2026-11-24, docs only)
- `REQUIREMENTS.md` section 2 (Roles) and section 3 (Foundation) were still unticked although the code and tests have existed for weeks. Checked the code before ticking: `apps/schools/models.py` (`School`, `Membership.Role` = owner/admin/teacher/bursar/parent/student), `apps/academics/models.py` (`AcademicSession`, `AcademicPeriod`), `apps/schools/permissions.py` (`role_required`, `require_role`, `RoleRequiredMixin`), `apps/schools/service_helpers.py` (`ensure_owned`), `apps/schools/lookups.py` (`get_for_school_or_404`)
- Ticked: School Owner, School Admin, Teacher, Bursar; School model, Membership, tenant isolation + managers, Academic Session/Period, backend role checks. Each tick carries a short note naming where it is enforced
- Deliberately left unticked with a "NOT BUILT" note: **Platform Super Admin** (no platform role exists; Django admin only, already in Known issues) and **Student** (`Membership.Role.STUDENT` exists but no student login/portal — matches the recorded decision to defer it)
- Also cleared three Known-issues lines that were already resolved: login limiting "arrives with H2" (H2 verified), "users without email cannot reset until T7d" (T7d + T7e SMS codes verified), "No audit log yet (T15)" (T15a verified)
- Flagged, NOT changed (needs owner decision): line 628 says the real templates still use indigo/slate and "must be moved to the palette (T19)", while the board marks T19 DONE (verified). A grep confirms 136 indigo/slate class usages remain across templates (heaviest: `admissions/applicant_detail.html` 15, `results/report_card.html` 12, `classes/class_detail.html` 8, `audit/list.html` 7). Either T19's scope was the shell only, or the palette pass is still open — the final UI pass should own it
- Docs only, no code or templates touched; no migrations; suite not re-run (last recorded run 604 passed). Commit: `docs: tick built roles and foundation items in requirements`

### T14c dashboards VERIFIED by owner + test bursar account seeded (2026-11-16, docs + dev data)
- Owner walked the dashboards with live data and said they are good: T14c marked DONE (verified). Owner accepted the dashboards as-is — "Latest notices" card KEPT; matching teacher/parent/bursar dashboards to the canvas designs deferred to the final UI pass (owner will upload the latest design)
- Dev DB: created test account `bursar1` (BURSAR @ Five Star Model School, password known to owner, dev-only). Recorded 3 payments through `fees.record_payment` via a RequestFactory request shaped like the middleware's (same pattern as conftest `make_request`), so every payment is audited under `bursar1`: INV-0001 Aishat ₦110,000 cash FSS-RCPT-002 (paid), INV-0002 Femi ₦45,000 transfer FSS-RCPT-003 (part paid), INV-0003 Olumide ₦45,000 transfer FSS-RCPT-004 (part paid)
- Term state after seeding: 74 invoices (70 unpaid / 3 part paid / 1 paid), 4 payments. First Term 2026/2027 is the school's current period
- Note for later: no app flow creates staff accounts — teachers/bursars were created via /admin/; a future "Add staff member" page would be a nice post-pilot addition. Student logins confirmed NOT built (by design for now; deferred until after T18/T20/T21 — pilot pupils don't need accounts, parents already see child data)

### Fix round 2: printed invoice must read as a document, not boxed cards (2026-11-16, 604 passed)
- Owner's second report: paper still carried the app look (gray page background, rounded white cards with rings/shadows). Round 1 had removed only the nav chrome
- Now the invoice area loses its card styling on print: student/summary/fees-table wrappers print with no rounding, no shadow, no ring, transparent background and zero padding (`print:` variants in `templates/fees/invoice_detail.html`); the top two-column grid prints stacked (`print:block`); the print masthead gained a heavy rule under it
- Global print base added to `static/src/input.css`: `body { background: #fff !important }` under `@media print` — the app background can never print again. `templates/base.html` content wrapper now drops its padding/max-width on print and `main` drops its bottom padding
- CSS rebuilt; `pytest -q` 604 passed. Template/CSS only, no migrations
- Owner check: print preview should show masthead → student details → totals → item table as plain text with rules, like a real invoice
- Commit: `fix: invoice prints as a document - cards flattened, white paper`

### Fix: invoice printed the whole page instead of the invoice card (2026-11-16, 604 passed)
- Found by the owner during the T13 browser verification (pre-T18 check of T13/T10/T14c/T19b): using the browser's print on the invoice detail page printed the app chrome (sidebar, top bar, tabs, forms), not the invoice
- Fix is print styling only, no view/model changes: `templates/base.html` marks drawer, top bar, desktop sidebar and bottom tab bar `print:hidden` and drops the `md:pl-60` offset on print (every page now prints clean); body prints on white; `templates/partials/fees_tabs.html` tabs `print:hidden` (all fee pages); `templates/fees/invoice_detail.html` hides the Record-payment/Payments-received action cards on print, adds a print-only masthead (school name + town/state + invoice number + term — details the screen header supplied) and a screen-only "Print invoice" button (`window.print()`)
- CSS rebuilt (`print:` variants compiled). `pytest -q` 604 passed; no migrations (template-only)
- Owner check: reopen an invoice, click "Print invoice" (or Ctrl+P) — paper should show masthead + student card + totals + item table only
- Commit: `fix: print styles - invoice prints as invoice card only`

### T17 REST API VERIFIED by owner (2026-11-16, docs only)
- Owner checked the API and said "verified": `/api/v1/me/` returned JSON while logged in and the token endpoint worked. T17 marked DONE (verified). No code changes; suite stands at 604 passed.
- Next: T18 production deployment on Render (spec → owner approval → build), then T20 profile photos, T21 public school pages, final UI pass.

### T17 REST API v1 built (2026-11-12, commit `005a715`, 604 passed)
- Spec approved by owner: SMALL read-only API, token auth for future phone apps, 5 GET endpoints, no writes
- New app `apps.api`, DRF 3.18.3 + `rest_framework.authtoken` added to settings and requirements.txt; mounted at `api/v1/` (namespace `api`); `REST_FRAMEWORK` block in base.py (Token + Session auth, IsAuthenticated, JSON-only renderer). Token table migrations (shipped by DRF) applied to the dev DB — `makemigrations --check` stays clean
- `POST /api/v1/token/` — identifier (username/email/phone via T7e `resolve_user`) + password → token. Same lockout as the web: resolves to the username, so django-axes locks username+IP after 5 failures; failures all return the identical generic 400, and the locked-out 6th attempt returns the middleware's 429. KEY DRF LESSON: axes sets `axes_locked_out` on the request it is given — DRF's wrapper is a different object, so authenticate must be called with `request._request` (the raw HttpRequest) or AxesMiddleware never fires
- Read endpoints (all GET, role re-checked per call, school from membership — never user input): `/me/` (any member: school/role/session/period), `/children/` (parent: linked children + fee owed via the portal's `_invoice_rows` + published count), `/children/<id>/results/` (parent: published results + average; GuardianLink re-checked; foreign/unlinked 404), `/announcements/` (same audience rule as the board, managers see all, latest 25), `/timetable/my/` (teacher: own lessons via `covering_slots`, grouped by day)
- Membership rule for tokens (browser requests keep the middleware's session choice): a token request acts as the user's single active membership; 0 or several memberships → 403 "choose your school on the website first" (a device has no school chooser). Multi-school owners use the web app
- Tests 37: `test_token.py` (10: username/email/phone identifiers, same token twice, generic 400s, ambiguous simulated via monkeypatch since the DB forbids duplicate emails, 5-failure 429 lockout, GET 405, token header works) + `test_read_endpoints.py` (27: /me/ role+session, bare user 403, multi-school 403, anonymous 401, full role matrix on children endpoints, my-timetable non-teachers 403, owed 10000.00 from 15000 invoice − 5000 payment, published rows + average 75.0, APPROVED-but-unpublished hidden, unlinked/foreign/non-numeric child 404s, audience filtering + archived hidden + tenant isolation, teacher sees only own lessons (colleague's + break absent), empty without current session)
- Checks clean; no new migrations. Owner spot-check: hit `/api/v1/me/` logged in (JSON), or POST identifier+password to `/api/v1/token/`
- Commit: `feat: REST API v1 - token login and five read-only parent teacher endpoints, 37 tests`

### T16 VERIFIED (2026-11-12, docs only)
- Verified the owner's T16 verification directly: `backups/school-saas-backup-20261110-140553.json` (688 KB, 2026-11-10 14:05) exists on disk; `main` up to date with `origin/main`; GitHub Actions `tests` run #20 (commit `7ffdc5b`) **completed successfully** (all recent runs green). No code changes.
- Also agreed the build order 2026-11-12: T17 REST API → T18 deploy → T20 profile photos → T21 public school pages → final UI pass; Analytics stays optional.
- Next: T17 REST API spec (endpoints, auth, roles) → owner approval → build.

### T16 security hardening closed as built; disk full found and cleared (2026-11-10, 567 passed)
- Found the previous session's T16 work uncommitted in the tree, and 5 of its 7 backup tests failing. Root cause: `dumpdata` (called inside `db_backup`) needs DB access, and pytest-django refuses it without the `@pytest.mark.django_db` mark — the tests were missing it. Added the mark to the 5 data-touching tests; no app-logic change
- Work landed in commit `12d30b3`: `apps/core/management/commands/db_backup.py` (dumpdata JSON dump, natural keys, excludes contenttypes/permissions, keeps newest N (+7 default), refuses under DEBUG unless `--force`), tests `apps/core/test_backup_command.py` (7 incl. rotation and never touching unrelated files), settings `BACKUP_DIR`, `.env.example`, `backups/` git-ignored, and a T16 regression test in `apps/accounts/test_lockout.py`: after T7e, logging in with an EMAIL identifier still locks the account after 5 attempts (axes locks the resolved username, not the typed identifier)
- Also closed H6 in commit `188e453`: the GitHub Actions workflow was never committed ("code provided" had been lost). New `.github/workflows/tests.yml` — ubuntu-latest, Python 3.11, real PostgreSQL 16 service, WeasyPrint pango libs, then `check` + `makemigrations --check` + `pytest -q`. New `requirements.txt` (pins of the working venv; none existed before)
- Environment incident: C: drive was 0 GB free, pytest died with `OSError: Errno 28 no space left on device` (mass of E errors that looked like real failures). Owner emptied the Recycle Bin — 11.7 GB freed. LESSON: a wall of E errors can be environmental; check disk space before debugging test logic
- Checks clean, `makemigrations --check` clean; suite 567 passed (549 + 7 backup + 1 lockout regression + rest)
- Owner verification steps: `python manage.py db_backup --force` in a terminal (real dump under `backups/`), and push so the `tests` workflow goes green in the Actions tab
- Commits: `12d30b3`, `188e453`

### T7e VERIFIED by owner (2026-11-10, docs only)
- Owner approved T7e in the browser (they said "approved"). Marked DONE (verified) in the board and REQUIREMENTS.md. No code changes.
- Owner also requested during verification: a show/hide eye on password fields — done as its own commit `70b2aa4` (next entry below).
- SMS delivery is console-only in dev BY DESIGN until T18 — owner understood the code shows in the terminal during the reset check.
- Next: T16 security hardening (spec → approval → build).

### Password show/hide eye toggle (2026-11-10, owner request during T7e verification, 559 passed)
- Eye/eye-off button on every password box: login (T7e identifier + password), reset "Choose a new password" (both fields), forced temporary-password change page. Toggle flips the input type and swaps the icon; name discarded, `aria-label` follows state
- Reusable component `templates/components/password_toggle_button.html` (takes `target_id`); delegated click handler in `templates/base.html` so it works on BOTH shells (login has no member nav or drawer script)
- `force_change.html` rewritten from raw `{{ field }}` widgets (Django default markup, unstyled) to the same hand-written styled fields as `password_reset_confirm.html` — template-only, field names `new_password1/2` unchanged so all tests pass as-is
- Files: `templates/base.html`, `templates/components/password_toggle_button.html` (new), `templates/accounts/{login,password_reset_confirm,force_change}.html`, `static/css/output.css`
- Checks clean; CSS rebuilt (pr-10 etc. compiled); full suite 559 passed
- Commit: `feat: password show/hide eye toggle on all password fields`

### T7e Login by phone/email + one-time codes finished and committed (2026-11-10, commit `3da4f47`, 559 passed)
- Resumed the uncommitted T7e work found in the tree from the 2026-11-09 session and finished it
- What the feature does: login box now accepts username, email or phone (resolve → authenticate the resolved username so django-axes locks exactly as before); password reset page takes one identifier too — email user gets the unchanged T7c emailed link (free), phone-only user gets a 6-digit SMS code (10 min TTL, single use, 5 wrong entries void it, max 5 codes per user+purpose per hour); activation link `accounts:activate/<uidb64>/` for users created with unusable passwords now actually issues a code before the choose-password step
- New: `apps/accounts/identification.py` (resolve_user, AmbiguousIdentifier), `normalization.py` (Nigerian phones → +234…), `channels.py` (email sender real; SMS sender console-only until T18 so nothing paid can happen in dev), `forms.py` (IdentifierAuthenticationForm, IdentifierForm); models `OneTimeCode` (hashed code, purpose, attempts) + `SmsLog` (per-school billing, null when memberships are 0 or >1); migration `accounts.0003` (already applied to dev DB)
- Bugs fixed while finishing: phones were stored as typed so normalized lookups missed them → `User.save()` now normalizes (test updated in students parent test); email-path reset used Django's default `registration/` templates that do not exist here → now passes the project's `accounts/password_reset_*.txt` (failure was hidden by the deliberate generic-response `except`); activation flow never sent its code → issue on link visit, no-channel users redirected to login (office should use T7d temp password for those)
- Tests: `test_identification.py` (9: normalization matrix, username/email/phone resolution, unknown → None, duplicate email/phone refused by DB constraint incl. case-insensitive), `test_codes.py` (14: hash-only storage, new code expires the previous, no-channel refuse, email/SMS channels, 6th code refused, rate limit per purpose, SmsLog school attribution incl. two-school null, wrong/used/expired codes, 5 guesses void, purposes independent), `test_password_reset.py` rewritten (11: email/username/unknown/phone start, full email flow, full SMS flow incl. single-use + login by reformatted phone, code page guard, activation happy path + dead link + garbage link), `test_login.py` +4 (email identifier, phone in two formats, unknown → generic error)
- Checks clean, CSS rebuilt. Owner next: browser-walk login with email and phone, and an SMS reset (code shows in the console log in dev)
- Commit: `feat: login and password reset by username, email or phone with one-time codes (T7e)`

### T15b documents VERIFIED by owner (2026-11-04, docs only)
- Owner walked the documents pages and confirmed "DONE verified". T15b marked DONE (verified). No code changes; suite stands at 517 passed.
- T15 module closed: audit log (verified) + documents (verified). Analytics left optional — owner decides later.

### Fix: login lockout time was silently ignored (2026-11-04, commit `18f793b`)
- `AXES_COOLbOFF_TIME` typo in `config/settings/base.py` meant django-axes never received the 15-minute value — lockout duration used library defaults. Confirmed the setting is NOT read under the typo name (axes reads `AXES_COOLOFF_TIME`)
- Fixed the spelling; added regression test `test_lockout_time_is_actually_configured` to `apps/accounts/test_lockout.py` (a settings assert is the right guard: the failure mode is "setting missing", which no functional lockout test caught). 5 lockout tests pass
- Owner advised of the change; agreed direction was "fix it now as its own tiny commit"

### T15b Documents with controlled access (2026-11-04, 517 passed)
- Spec approved by owner over T15b discussion: 3 audiences (Managers only / All staff / Everyone incl. parents; per-class targeting deferred), LOCAL file storage now with cloud (Cloudflare R2 free tier recommended) deferred to T18 — the decision rationale: serve downloads through the view so the storage swap later is settings-only
- New app `apps.documents` (INSTALLED_APPS after apps.timetable). Model `Document` (ValidatedSchoolModel): title, category/description free text, `file` (FileField, `upload_to=documents/school-<id>/<uuid>_<name>` so two uploads never overwrite each other), audience (default MANAGERS — safest), `uploaded_by` Membership FK (clean() refuses non owner/admin + ensure_same_school), is_active archive flag, index (school, audience, is_active). Guard in `clean()`: extension allowlist (.pdf .doc .docx .xls .xlsx .png .jpg .jpeg .txt up to 20 MB — size checked only on fresh/uncommitted files), friendly messages
- Services `upload_document` (owner/admin only, audited `documents.document_uploaded`) and `archive_document` (never deletes; audited `documents.document_archived`, ensure_owned refuses foreign docs) + shared `may_view(member, document)` + single AUDIENCE_ROLES map (managers = owner/admin; staff adds teacher+bursar; everyone = all roles)
- Pages (`documents/`, namespace `documents`): list — managers see all, every other role only documents whose audience includes their role (same idea as announcements, one map reused from services), 25/page; share form reuses `templates/form_page.html` (gained `enctype="multipart/form-data"` behind `form.is_multipart` so old text forms are untouched); `Open` download served through `FileResponse` with `may_view` re-checked on EVERY download, active-only, foreign school 404, no direct media URLs anywhere; "Take down" POST-only for managers. Nav "Documents" for all roles (after Announcements)
- Settings: `MEDIA_URL/MEDIA_ROOT` added to base.py; `MEDIA_ROOT` in test points to a temp dir so uploads never touch project files; `media/` already git-ignored; media serving is deliberately NOT wired into urls.py (secure by default)
- Tests 21 (`apps/documents/tests.py` 7 model incl. tenant isolation + role/extension/size refuses; `test_services.py` 6 incl. upload audit, teacher/bursar 403, invalid audience, archive keeps row, foreign archive refused; `test_views.py` 8 incl. full role matrix on the list, parent downloads everyone-doc but 403 on managers-only, foreign download/archive 404, archived 404, non-manager submit 403)
- Migrations `documents.0001_initial` applied; checks clean; CSS rebuilt; suite 517 passed
- Commit: `feat: documents with controlled access - audiences, server-checked downloads, 21 tests`
- Owner next: as owner upload a PDF to everyone + one managers-only; check Documents list as teacher/bursar/parent; download link; take down

### T15a audit log page VERIFIED by owner (2026-11-04, docs only)
- Owner checked /audit/ in the browser. T15a marked DONE (verified). No code changes; suite stands at 496 passed.
- Next: T15b documents (spec → approval → build).

### T15a Audit log page (2026-11-04, 496 passed)
- Spec approved by owner including the date range filter (owner asked for it; recommendation accepted). Metadata stays hidden in v1 — it lives in the DB and admin already
- `/audit/` view `audit_list` in `apps/audit/views.py`: `@role_required(OWNER, ADMIN)`; `AuditLog.objects.for_school(request.school)` only, so null-school rows and other schools never show; newest first via model Meta; 25/page with the admissions try/except paging pattern
- Filters: one `q` box (icontains `actor_label`/`action`/`target_repr`, same pattern as admissions) + optional `from`/`to` date inputs applied as `created_at__date__gte/lte`. Dates parsed with `date.fromisoformat` in try/except — garbage values are dropped silently, never a 500. Pagination is page-local in `templates/audit/list.html` (not the shared component) so q/from/to survive moving between pages; columns When/Who/Action/Target, "—" for blank targets, "system" for blank actors
- Columns confirmed against `apps/audit/models.py` (`Action` is the `<area>.<verb>` string; `target_repr` up to 200 chars). Nav "Audit log" added after Fees, MANAGERS only (`apps/core/navigation.py` one line); URL include added at `audit/` (namespace `audit`)
- Tests `apps/audit/test_views.py` (10): anonymous → login, teacher/bursar/parent 403, newest-first order (q-filtered so the force_login signal's `auth.login` noise rows never distort assertions), tenant isolation (school B entry absent with q filter), search matches who/action/target, empty state on no match, date range (row backdated to 2026-01-15 shows inside 10th-20th window and today's row does not; wide from-window shows both), garbage dates ignored, 28 rows → page 1 of 25 + "Showing 1 to 25 of 28" + page 2 has 3, filters survive page 2 links
- No models, no migrations (`check` + `makemigrations --check` clean); CSS rebuilt; full suite 496 passed
- Lesson: AuditLog backdating in tests — the model blocks `.update()`/`.delete()`/re-save by design, so the date test backdates via a plain `QuerySet(AuditLog).filter(pk=...).update(...)`, the only write path that bypasses the immutability guard (test-only, never in app code)
- Commit: `feat: audit log page - read-only list with search and date range, 10 tests`
- Owner next: open /audit/ in the browser as owner/admin and confirm the table, search, date filters and pagination (teacher/bursar/parent stay 403)

### T14c admin dashboard canvas rebuild committed (2026-11-04, commit `c208a4a`, 486 passed)
- Checks (`check`, `makemigrations --check`) clean, CSS rebuilt as before; owner approved keeping the "Latest notices" card (not on the canvas) and asked to defer ALL further dashboard design (admin polish + teacher/parent/bursar matches) to a final UI pass after the backend tasks T15→T7e→T16→T17→T18
- Files: `apps/core/selectors.py`, `apps/core/views.py`, `apps/core/test_dashboard.py`, `templates/core/dashboard.html`, `templates/core/dashboard_sections/manager.html`, `static/css/output.css`
- Next: T15a audit log page (spec → owner approval → build)
- Owner compared the browser with `Admin dashboard.png` and said it was different. Work in the working tree right now:
  - Manager dashboard layout matches the canvas: page header `Dashboard` + subtitle `School · session · term` + teal `Register student` button → `students:create`; 4 stat cards **Students / Teachers / Attendance today % / Outstanding fees (amber)**; left card **Fees collected by class** with teal progress bars per class (few `widthratio` collected/expected); right card **Needs your attention**: Results waiting for approval (info chip "N sheets"), New applications to review (warn chip N), Attendance not taken today (bad chip "N classes"); keeps a "Latest notices" card that is NOT in the canvas (decision pending with owner: keep or drop)
  - Selector additions in `apps/core/selectors.py`: `_attendance_today(school)` (present-share formula identical to the attendance page + counts registers not taken today across active classes/sections) and `results_waiting` (sheets submitted/reviewed this period)
  - `apps/core/views.py`: `_manager_presentation` builds subtitle/button/chip labels; `_dashboard_for(role, school, membership, session, period)` now takes session
  - Non-manager roles keep the welcome card + their sections (unchanged)
  - Tests updated in `apps/core/test_dashboard.py`: manager test now also asserts attendance pct 75 (3 present of 4 in one register), missing 0, `results_waiting` 2, subtitle starts with school name, "Register student" rendered. 10 dashboard tests pass, full suite 486
- LESSON for tests: fixtures must be requested as test parameters — referencing the fixture function name (`klass`) inside the body silently gives the function object, not the data
- REMAINING: checks, CSS rebuild, browser check by owner, commit, docs update, then owner decision on notices card + whether teacher/parent/bursar dashboards get matched to `Teacher dashboard.png` / `Parent app (phone).png` canvases

### T14c Role dashboards (2026-11-04, 486 passed) — committed `2b97420`, superseded by the canvas rebuild above
- `/dashboard/` left as the single URL; view stays thin and dispatches on role via new `apps/core/selectors.py` (read-only, active school + current/last period only; empty school = zeros + amber "No term is marked current" note)
- Role blocks (real data only, no charts): **Owner/Admin** active students, teachers, admissions waiting (applied/reviewed), fees expected/collected/outstanding/rate (reuses `fees_overview`), latest notices; **Bursar** same money stats + 5 newest payments this term (`fees:payment_list` link) + notices; **Teacher** periods today (coverage rule), draft sheets only I can still fill, teaching count cards, notices; **Parent** children cards via `children_for` with term fee owed (subquery totals mirroring the fees module) + published-results counts + notices. Student role gets the plain welcome card
- Notice audience on the dashboard follows the notice board rule (managers all; roles everyone+own audience); archived never shown
- One shared rule extraction: `apps/subjects/selectors.py` `assignments_for` + `assignment_covers` (class-wide covers every section, exact-section only its own, subject must match) — now used by score-entry eligibility, timetable, and the dashboard; `apps/timetable/selectors.py` `covering_slots(school, session, membership, day)` and `timetable:my_timetable` refactored onto it, behaviour unchanged (all timetable tests green)
- Templates `templates/core/dashboard_sections/{manager,bursar,teacher,parent}.html` reuse fees-home stat markup + shared components; money via `{% load humanize %}` `₦…|intcomma`
- Tests `apps/core/test_dashboard.py` (10): manager real counts (graduated/admitted excluded, rate 40), manager no-session empty-state, Beta-school numbers never leak (counts + name), bursar money + this-term payments only, teacher today's periods (other day + break excluded) + draft sheets only mine + published/foreign-subject hidden, school B teacher sees nothing from school A but own sheet, parent children with owed 15000 (parents audience only, staff hidden), unlinked child never listed
- Test conventions learned: pytest classes MUST be named `Test*` (`XxxDashboardTests` collected nothing); ValidatedSchoolModel runs `clean()` on save so every child row needs `school=`; PUBLISHED result sheets need `submitted_by`; announcements require an owner/admin publisher
- CSS rebuilt; `check` + `makemigrations --check` clean. Owner should next walk each role's dashboard in the browser (welcome line includes the term)
- Commit: `feat: role dashboards - manager bursar teacher parent with real data only, 10 tests`

### T14b verified in browser (2026-11-04, docs only)
- Owner walked the timetable pages (class grids + teacher "My timetable") and confirmed they work. T14b marked DONE (verified).
- No code changes. Suite stands at 476 passed.
- Next task: T14c announcements/notifications.

### Teacher "My timetable" (2026-11-03, 476 passed) — follow-up to T14b, owner request
- Owner asked whether every teacher gets their own timetable. Answer: the office still builds the single class timetable (one source of truth, no clashes); the teacher's personal view is DERIVED. Built `/timetable/my/` (namespace `timetable:my`)
- `my_timetable` view: a lesson slot belongs to the signed-in teacher when one of their TeacherAssignments for the current session covers it — exact-section assignment covers that section only, class-wide covers every section and the whole-class slots. Breaks are lessons-never (no subject → never "mine"); assigned slots with foreign sessions/subjects can never match
- Page: day groups (Monday first, only days with own lessons), each row `Subject · section · Class · time range`; empty state tells the teacher their schedule appears once the office places periods on a class they teach. Home page shows a "My timetable" button for teachers (not managers)
- Owner/admin can open the route but it is empty by design (no TEACHER assignments); bursar/parent 403
- Tests `apps/timetable/test_views.py` +3: covered-lessons only (colleague's subject and the break absent), exact-section rule shows A but not B, another school's same-subject lesson never appears
- Lesson kept: Subject is school-owned — school B cannot reuse school A's Subject instance in a slot; tests must create a per-school subject
- CSS rebuilt, `check` + `makemigrations --check` clean. User action: as a teacher check Timetable → My timetable
- Commit: `feat: teacher My timetable - own lessons derived from assignments, 3 tests`

### T14b Timetable complete (2026-11-03, 473 passed) — DONE (unverified, owner to check in browser)
- Fixed the 2 paused service tests: overlap regex is `match="already runs"` (service wording was always correct); the archive/restore audit helper now orders by `id` (audit ties within the same second). 22/22 model+service tests pass
- Pages (`a5c343e`): `/timetable/` home — class cards with section + period counts for the CURRENT session (owners/admins see all classes; teachers only classes they have a TeacherAssignment for this session); `/timetable/classes/<pk>/` grid — day sections (Mon-Sun, only days that have slots) with rows `title · time range · section · teacher`, add-period form in a collapsible card, "Take off" per slot; `timetable:add` is a GET/POST form page; archive/restore are POST-only
- Teacher derivation: `_teacher_names(slot)` reads TeacherAssignment for (session, class, subject) — exact section assignment preferred, class-wide fallback; never stored on the slot. Lessons with no assignment show "no teacher assigned"; breaks never show a teacher
- Forms `SlotForm` (school/class/session fixed by view): subject choices = subjects the class takes (ClassSubject), optional section, label (cleared for lessons; required for breaks via form AND model), day, start/end times. The class's subjects come pre-filtered so an untaught subject cannot even by posted in cleanly — invalid-choice errors keep the slot count at 0
- Nav "Timetable" for owner/admin/teacher only (bursar/parent do not see it). URLs included at `timetable/` (namespace `timetable`). All lookups via `get_for_school_or_404` / `for_school`
- Tests: `apps/timetable/test_views.py` (11): anonymous login wall, bursar/parent 403, owner home counts, teacher sees only taught classes (grid 403 otherwise), teacher read-only (no Take off, archive POST 403), tenant isolation 404 on foreign grid + foreign slot archive/restore, owner posts lesson AND break (2 audits) but a lesson with a label / break without one are refused, untaught subject never lands, overlap friendly message, archive → empty grid → restore with audited history
- Test-agile notes (for future module copies): TeacherAssignment requires a TEACHER-role membership (owners cannot be assigned); login signals create an audit row, so filter audit assertions by action prefix; the add-slot helper needs its own `ends_at` when `starts_at` varies
- CSS rebuilt, `check` + `makemigrations --check` clean. Owner should next walk: sidebar Timetable → class grid → add a period → take it off
- Commit: `feat: timetable - class grids with slot rules + pages, 11 view tests`

### T14b Timetable PAUSED — resumed and finished the same day (2026-11-03)

Owner approved the design: slot per class (optional section override), subject=None = break/assembly (label required), teacher always derived from TeacherAssignment (never stored on the slot), 7 weekdays, overlap refused.

**DONE — apps/timetable model (11/11 model tests passing):**
- New app `apps.timetable` registered in `config/settings/base.py` after `apps.announcements`
- Model `TimetableSlot` (ValidatedSchoolModel): session (per-session config like fees/results), school_class, section (null = whole class), subject (null = break/assembly), label (required when subject is null, forbidden when a subject is set), day (WeekDay IntegerChoices 1-7), starts_at/ends_at TimeFields, is_active archive flag, created/updated
- Rules: `clean()` runs ensure_same_school(session/class/section/subject), section-belongs-to-class, end-after-start, break-label rule, and `_refuse_overlap()` — same school+session+class+day, times overlap, is_active=True; a whole-class slot overlaps every section slot, a section slot overlaps the class-wide slot and its own section only (two sections may differ)
- DB: unique (school, session, class, day, starts_at) + same for section, BOTH conditioned on is_active (archived slots free their exact start time but false duplicates among archived rows are possible — accepted, clean() guards all normal saves); CheckConstraint end>start; index `tt_lookup_idx`
- Migration `timetable.0001_initial` created AND applied
- Admin registered. Files: `models.py`, `admin.py`, `apps.py`, `tests.py` (11 tests: lesson saves, break needs label / lesson must not have one, end-after-start, occupied time refused, same times fine in other school/day, archived frees time, tenant isolation by id, foreign refs refused field by field, section-belongs-to-class, sections may differ but respect class-wide grid). Helpers `make_class`/`make_subject`/`slot` live in `apps/timetable/tests.py` and are reused by the services tests

**WRITTEN, 2 TESTS STILL FAILING — apps/timetable/services.py:**
- `create_slot(request, *, session, school_class, section=None, subject=None, label="", day, starts_at, ends_at)` — owner/admin only (MANAGE_STRUCTURE_ROLES), school always from request, friendly refusals for foreign class/section/subject, break-label rule, wraps save so overlap/duplicate surface as ValidationError; audits `timetable.slot_created` with class/day/period/subject details
- `set_slot_active(request, slot, active)` — archive/restore, never delete; audits `timetable.slot_archived` / `timetable.slot_restored`; no-op if state already matches
- `copy_slot_to_session(request, source_slot, *, session)` — copies a period onto another session's timetable by re-calling create_slot; ensure_owned on both source and target session
- Test file `apps/timetable/test_services.py` (11 tests written): owner places + audit, teacher/bursar/parent refused, overlap friendly message, sections differ + stray section refused, break label through service, foreign class refused, foreign slot cannot be archived, archive→restore keeps row + 3 audit entries, archived slot frees time, copy to next session, copy refuses foreign session

**THE 2 FAILURES + HOW TO FIX (verified output seen):**
1. `test_overlap_gives_a_friendly_message` — test regex is wrong, the SERVICE IS CORRECT. Actual message: "Something already runs for this class on Monday at 09:00-09:40 (Mathematics)." → change the test to `match="already runs"`
2. `test_archiving_then_restoring_keeps_history` — `actions()` reads `AuditLog.objects.values_list(...)` and the model orders NEWEST-FIRST (like `.latest()`), so the list comes back reversed. → change the helper in `apps/timetable/test_services.py` to `AuditLog.objects.order_by("id").values_list("action", flat=True)` (same trap as the 2026-10-28 results note: audit timestamps/ordering)
- After fixing those two: run `pytest apps/timetable` (expect 22 passed), then the FULL suite

**REMAINING FOR T14b (do in this order):**
- Views `apps/timetable/views.py` + `forms.py` + `urls.py` (namespace `timetable`): `/timetable/` class listing (owner/admin see all; teacher sees classes they teach per the results `_my_classes` assignment rule), `/timetable/classes/<pk>/` grid page — grid by day x time with slots in order, add-slot form for owner/admin (class-scoped subject choices, optional section, optional label for breaks, day + start + end), POST new-slot, POST remove (archive) a slot; every lookup via `get_for_school_or_404`
- Teacher display rule (agreed): the slot's teacher = TeacherAssignment for (session, class, subject) with exact section match preferred, class-wide fallback — same precedence idea as `ensure_can_edit_scores`, never a stored field
- Nav entry "Timetable" in `apps/core/navigation.py` — recommend visible to owner/admin/teacher (ALL = None would show to bursar/parent too; decide: owner/admin/teacher only)
- Templates `templates/timetable/home.html` + `grid.html` reusing shared components; mobile-first (bottom bar already exists)
- Add `config/urls.py` include, CSS rebuild (`.\tailwindcss.exe -i static/src/input.css -o static/css/output.css --minify`), `python manage.py check`, `makemigrations --check --dry-run` (no new migrations expected), full `pytest`
- Update REQUIREMENTS.md module 11 tick, PROJECT_STATE task board, commit `feat: timetable - class grids with slot rules`, push
- THEN T14c dashboards

### T19b Nav shell rebuilt to the design canvas (2026-11-03, 440 passed)
- Owner said the nav did not match the canvas on mobile/desktop; rebuilt `templates/base.html` from `Tablet layout.png`, `Admin dashboard.png` and `Parent app (phone).png`
- Desktop (md+): fixed left sidebar w-60 with brand, nav links (reuse `partials/nav_items.html` so `navigation.py` rules untouched), school/period + bell + POST logout at the bottom; NO top bar
- Phone/tablet (<md): teal top bar with Menu button (turned white-outline over teal), platform name, bell; Menu/More opens a slide-in drawer (backdrop + Esc + close button) containing the full nav, school/period, bell and POST logout
- Phone/tablet bottom tab bar for ALL roles: 3 role favourites + "More" (4 slots total, like the parent app canvas). Favourites per role in `apps/core/navigation.py` `FAVOURITES` + `bottom_bar_for()` (owner/admin: Dashboard/Attendance/Students; teacher: Dashboard/Attendance/Results/Announcements-order; bursar: Dashboard/Fees/Notifications; parent: My children/Notices/Alerts); fallback fills from `NAV_ITEMS` order. Context processor passes `nav_favourites` + `nav_more`
- Drawer toggles with a 30-line inline vanilla script (no new packages); single `{% block content %}` kept (first attempt had two — caught immediately by the suite); content gains `pb-28` + `md:pl-60` so the bar/sidebar never cover content; safe-area padding for iOS
- Non-member pages (login, school chooser) keep a plain header; logout stays POST-only everywhere
- 4 new shell tests (bottom bar + More for a 5-item member, none for anonymous, favourites respect roles when NAV_ITEMS is monkeypatched). Live shell check: owner bottom bar = Dashboard · Attendance · Students · Notifications · More
- CSS rebuilt. `check` + `makemigrations --check` clean. Owner should check the three layouts in the browser next
- Commit: `feat: nav shell to canvas — desktop sidebar, tablet drawer, phone bottom bar`

### T14a verified by owner (2026-11-03)
- Owner confirmed the announcements board works in the browser (notice board, add notice, take down) — T14a is DONE (verified)
- Docs only; no code changes. Next task: T14b timetable

### T14a Announcements (2026-11-02, 437 passed)
- New app `apps/announcements` (in INSTALLED_APPS after apps.notifications). Model `Announcement` (ValidatedSchoolModel): title, body, audience choice (everyone/staff/teachers/parents), `published_by` Membership FK (clean() refuses non owner/admin members), is_active archive flag, created/updated. Index on school+audience+is_active. Migration `announcements.0001` applied
- Services `create_announcement` (owner/admin; creates the notice, fans notifications out to the audience's	active memberships via `notify_memberships` — publisher skipped automatically, foreign-school/inactive members receive nothing, audits `announcements.announcement_created`) and `archive_announcement` (sets is_active False, never deletes, audits `announcements.announcement_archived`)
- Pages: `/announcements/` notice board visible to every role but FILTERED by audience (managers see all; teacher sees everyone+teachers; bursar everyone+staff; parent everyone+parents; archived never shown), pagination 25/page, audience chips, "Take down" POST button for managers; `/announcements/new/` form page (owner/admin); `/announcements/<pk>/archive/` POST-only. Nav "Announcements" for all roles
- Tests `apps/announcements/tests.py` (5: default audience, teacher/bursar cannot publish, foreign membership rejected both directions, tenant isolation by id, admin can publish to teachers) + `test_services.py` (8: audited creation, non-manager 403 with no row saved, everyone fan-out skips publisher, audience filter, inactive/foreign members get nothing, invalid audience saves nothing, archive deactivates without deleting, foreign archive refused) + `test_views.py` (9: login wall, owner sees all, teacher/parent/bursar audience filtering, archived disappears but row kept, teacher 403 on create+archive, create posts and audits, foreign archive 404)
- CSS rebuilt (new template compiled). `check` + `makemigrations --check` clean
- Owner should next check the notice board in the browser (announcement board, add a notice, take it down)
- Commit `4800bdc`

### T11 verified by owner + day-2 close (2026-11-01)
- Owner walked the admissions pipeline live: add → review → admit/decline → enrol with admission number — "everything works well"
- Module 4 ticked in Requirements.md with status notes; T11 marked DONE (verified)
- Commits this session: `52a3727` T7d password reset · `fe70a0d` T11a model · `7eb0eba` T11b services · `170ca17` T11c pages · docs commits. Pushed to GitHub
- NEXT: T14 dashboards/announcements/timetable per the build order (owner may swap in T7e or T20)

### T11c Admissions pages (2026-11-01, 415 passed)
- New `apps/admissions/forms.py`: ApplicantForm (school-scoped class choices), ReviewForm/DecideForm (optional note; decision as hidden value from the admit/decline buttons), ConvertForm (admission number + section list limited to the target class)
- Views (all `role_required(owner, admin)`, school from request, `get_for_school_or_404`): list with search (name/reference/guardian) + status filter + pagination (25/page), create page reusing `form_page.html`, detail page whose action cards follow the status (review → decide → enrol → enrolled link to the Student / declined note), POST review, POST decide, GET+POST convert (thin over the T11b service; duplicate admission number keeps the applicant ADMITTED and rejects cleanly)
- URLs `admissions/...` (list/create/detail/review/decide/convert), nav "Admissions" for owner+admin only
- Tests `apps/admissions/test_views.py` (9): anonymous → login, teacher/bursar/parent 403, tenant isolation (foreign applicant list-hidden and detail 404), create assigns APP-0001 + audit, validation error stays on form, status-driven detail actions, admit → convert → student created + applicant converted, decline hides enrol, foreign manager gets 404 on review/decide with no audit
- Bugs caught along the way: view read `cleaned_data` before `is_valid()` (AttributeError on empty submit) — fixed by relying on Django's required-field error; test helpers default to TEACHER role (403s) — explicit `role="owner"` now
- CSS rebuilt (new templates compiled). `check` + `makemigrations --check` clean
- Commit `170ca17`

### T11b Admissions services (2026-10-30, 406 passed)
- `apps/admissions/services.py`: `create_applicant` (owner/admin; APP reference auto like invoices with a count fallback for non-numeric tails), `review_applicant` (applied → reviewed, optional notes), `decide_applicant` (reviewed → admitted/declined, audited with the decision), `convert_applicant` (admitted → converted; refuses missing target class or date of birth with friendly messages; creates the Student through the existing `students.create_student` service so the admission-number rule, class etc. stay one rule; class history row handled there; sets `converted_student` and audits `admissions.applicant_converted`)
- Shared `_advance` guard for review/decide refuses wrong states ("An applicant who is applied cannot move to admitted..."); ensure_owned on every service; audit inside the same transaction
- Tests `apps/admissions/test_services.py` (10): creation + auto-numbering + audit, non-numeric-tail fallback, teacher/bursar refused, foreign applicant refused, full pipeline (review → admit → convert produces a real student with class history), workflow order enforced, declined never converts, class/DOB guards, duplicate admission number leaves the applicant ADMITTED and unlinked (nothing half-built), notes saved
- Commit `7eb0eba`; `check`, `makemigrations --check` clean

### T11a Admissions Applicant model (2026-10-30, 396 passed)
- Owner agreed the T11 shape before build: internal applicant pipeline only (public online applications stay FUTURE with T21), auto references `APP-0001`-style per school, 5 workflow states
- New app `apps/admissions` in INSTALLED_APPS. Model `Applicant` (ValidatedSchoolModel): reference, names, sex, optional date_of_birth and target_class (nullable at intake, needed before conversion), guardian name/phone/email, address, notes, status (applied/reviewed/admitted/declined/converted), converted_student FK (PROTECT), created/updated
- DB rules: reference unique per school ignoring case (`Lower("reference")`), `converted_applicant_has_student` CheckConstraint (CONVERTED requires a linked student, constraint style `condition=` to dodge the deprecated `check=`); clean() rejects foreign-school target_class/converted_student; PROTECT everywhere
- Admin registered (school/status filters, reference+names search); `SchoolClassAdmin` gained `search_fields` so `autocomplete_fields` passes admin.E040
- Side lesson recorded (stale model instances): T7d failures fixed this session came from tests holding a user instance while a service re-fetched + saved it — remember to refresh before re-login in tests
- Tests `apps/admissions/tests.py` (7): default status, case-insensitive reference uniqueness per school, tenant isolation by id, foreign target_class/converted_student rejected, converted-without-student IntegrityError, link kept
- Migrations `admissions.0001_initial` applied. Commit `fe70a0d`; `check`, `makemigrations --check` clean

### Report card 2.0 HTML restyle approved by owner (2026-10-30)
- Owner browser-verified the rebuilt HTML report card (masthead, details card, subjects table, totals/position/average strip, write-ins, signature placeholders, grading footer) and approved it — report card 2.0 is now fully DONE (verified)
- `report-card-sample-esther.pdf` deleted from the project root after approval
- No code changes; docs only
- Commit: `docs: owner approved report card 2.0 HTML restyle`

### T7d adopted from an earlier session: admin password reset + forced change (2026-10-30, 389 passed)
- Uncommitted T7d work was already in the working tree from an earlier session; owner chose "test then commit" before T11 started
- Scope landed: `User.must_change_password` (indexed BooleanField, migration `accounts.0002`); `apps/accounts/services.py` `reset_password(request, membership)` — owner/admin only, generates a readable 12-char temporary password (no 0/O/1/l/I so it survives being typed from paper), sets the flag, audits `accounts.password_reset` WITHOUT the password; view `member_password_reset` on the Parents list (POST-only, audit, safe `next` redirect); POST-only force-change page `accounts:force-change/` with `SetPasswordForm`, clears the flag after a strong password, audited `accounts.password_changed`; `ForcePasswordChangeMiddleware` after AuthenticationMiddleware keeps flagged users on the change page (logout + static exempt)
- Two failing tests fixed: they force-logged-in a STALE user instance carrying the pre-reset password attribute while the service had re-fetched and saved the user (`refresh_from_db` before `force_login`); the app logic was never wrong — a password reset SHOULD invalidate existing sessions. Debug prints removed from the middleware
- Tests `apps/accounts/test_password_admin.py` (8): temp password works + old one dead, audit without the password, admin may reset / teacher + bursar 403, foreign membership 404, flagged user kept on the change page, full flow (weak refused / strong accepted / flag cleared), mismatch changes nothing, anonymous → login
- Commit `52a3727`; suite 389 passed at the time, `check`/`makemigrations --check` clean

### Report card 2.0: ranking, totals, attendance + matching HTML design (2026-10-30, 381 passed)
- Owner reported the "Open full report card" HTML page looked different from the downloaded PDF — only the PDF had been redesigned. This task closes that gap
- **New School fields** (migration `schools.0003`, applied): `motto` (shown on report cards) and `show_ranking` (per-school toggle, the deferred ranking decision; default False, admin field label "show positions on report cards")
- **PDF redesigned** (`templates/results/report_card_pdf.html`) to the updated design canvas: Public Sans vendored to `static/fonts/` (regular/semibold/bold, `@font-face`; WeasyPrint gets `base_url=static/` so relative font paths resolve), teal top band, logo box + school block (with motto) + photo box masthead, "TERMINAL REPORT SHEET" title band, pupil details card (name, class, session, term, admission no., attendance, next-term start date), subjects table with per-component `/max` headers, summary strip (total score / average / position in class / promoted-to blank line), write-in rows (conduct/attitude/interest, teacher/head/parent remarks), signature boxes (placeholders — owner chose hand-signing for now; upload deferred to T20), grading-scale footer with ranges
- **View additions** (`_report_card_context`, shared by HTML + PDF so they cannot drift):
  - `_rank` + `_ordinal`: standard competition ranking (ties share a position: 90/75/75/61 → 1st, 2nd, 2nd, 4th), drive-by peer percentages from published SubjectResults
  - subject `total_max` from the `weights_snapshot` maxes; grand `total_score`/`total_max` across published subjects
  - attendance = present days of the pupil for the period from AttendanceSession/AttendanceRecord (own class, section registers only; other classes never count)
  - `next_term` = the session's next period by start date; grade chips mapped from the school's own scale (top grade green, then teal, then amber, else neutral — colour follows the scale, never a hard-coded letter)
- **HTML report card page** (`templates/results/report_card.html`) rebuilt to mirror the PDF: same masthead/details/table/strip/write-ins/signatures/footer structure in Tailwind (mobile-first, 2-col details, horizontal scroll on the table, `print:hidden` toolbar kept)
- Tests `apps/results/test_views.py` +5: ranking with tied pairs (1st/2nd/2nd/4th, class position "x of 4"), ranking hidden when toggle off, totals 160/200 average 80.0, attendance counts only the pupil's own registers, next-term date prefill. `_manager_member` now makes unique usernames
- Sample render exists as `report-card-sample-esther.pdf` (root, uncommitted) for the owner to view; delete after checking
- Commit `de606ef`; `check`, `makemigrations --check`, CSS rebuild clean

### Session close (2026-10-30) — parent portal closed, everything pushed
- Owner tested the whole portal live: parent1 dashboard → My children → child page (results with grades, fees balances) → Open full report card → Download PDF
- Owner feedback fixed two bugs on the spot:
  - child page grade column was blank (template used `grade_label`, field is `grade`) — regression test added (`aa76966`)
  - PDF signature labels too small — now 11.5pt bold with signature space (`a9ca2f3`)
- Dev data: all 11 Primary 1 A result sheets published through the real workflow via a seed script (per-subject teacher assignments had to be reused/created; primary-3 sheets left in draft on purpose). parent1 also linked to Esther FSS/2026/001 (has results). Seed data stays "active" (non-generic teachers existed); per-subject TeacherAssignment assign reuse; other classes untouched
- Commits this session: `58ebb6a` P1 My children · `fca9ab4` office parent accounts · `5f897d0` P2 child page · `3bc3ca4` P3 report card access · `4b71daa` docs · `aa76966` grade fix · `a9ca2f3` PDF labels — all pushed to GitHub (`c244484..a9ca2f3`)
- Test suite: 376 passed; `check` and `makemigrations --check` clean
- NEXT: pick T14 / T7e / T7d / T11 / T20 (details in "Next task" above)

### Parent portal P1-P3 + office parent accounts (2026-10-29, 376 passed)
- Owner chose the parent portal first, built in steps with owner browser-testing after each step ("after each i will test it")
- **P1 `apps/portal`** (commit "feat: parent portal step 1"): `/portal/` children page, `role_required(PARENT)`; children come from GuardianLink of the ACTIVE membership only (`children_for` selector); nav "My children" for parents only. Owner verified live. Demo parent seeded for testing: username `parent1` / password `Parent@1`, linked to Aishat Adekunle FSS/2026/003
- **P1b office parent accounts** (owner verified): Parents list (`students:parent_list`, search + child count) and Add parent account (`students:parent_create` → `create_parent` service: role-guarded, username uniqueness case-insensitive, password validated, audit `parent.account_created`, creates Membership with Parent role); children are then linked via the existing student detail "Add guardian". Owner registered a parent + link by themselves
- **P2 child page** (owner verified): `/portal/children/<pk>/` — read-only: class card, average of published subject percentages, fees owed card (amber when > 0), published-results table (per subject total/%/grade from PUBLISHED sheets via new `published_subject_results(school, pupil, period)` selector in `apps/results/services.py` — reused read source for report card and portal), fees table reusing the fees module's exact subquery totals (item_total/paid_total/balance_due → same numbers as bursar sees); no payment recording for parents
- **P3 report card for parents** (NOT yet verified): `student_report_card(_pdf)` now `@report_access` = SCORE_ROLES + PARENT; `_report_card_context` allows PARENT only with a GuardianLink for that pupil in the active school (else 403); teachers keep the assignment rule, managers pass, bursar 403. Child page gains "Open full report card" + "Download PDF" buttons (current period)
- Tests: apps/portal (20), 11 new in apps/students/test_parent_management.py. Tenant isolation: another parent's child 403, foreign-school child 404, two-schools-one-user leak test, parents-only report card rule
- Known leftover: all existing results tests still pass (the old report-card "parent 403" test parent has no GuardianLink, so it remains 403)

### T12d: PDF report cards with WeasyPrint (2026-10-29, 345 passed)
- Owner asked the PDF to "print the result area only, look like a real standard result". Setup: `weasyprint==70.0` pinned in `requirements/base.txt`; the Windows GTK runtime (needed by pango) was installed once and its bin folder appended to the user PATH — app code stays portable (CI/Render just install libpango via the updated `.github/workflows/tests.yml`)
- Data refactor: `apps/results/views.py` now has `_report_card_context` (pupil/period fetch, teacher-assignment rule, published sheets, scores by component name, component `columns` from the `weights_snapshot` union, average, scale legend) used by BOTH the HTML card and the PDF, so they can never drift
- New view `student_report_card_pdf` → `/results/students/<pk>/report-card/<pk>/pdf/` (name `results:report_card_pdf`): renders `templates/results/report_card_pdf.html` (standalone A4 document, serif fonts, school header with address/phone, TERMINAL REPORT title band, pupil details box, bordered subject table S/N | Subject | component columns | Total | % | Grade | Remark, average row, grading-scale line, Class Teacher + Head/Principal signature lines and a validity stamp) and streams `application/pdf` with `attachment` filename like `report-card-FSS-2026-006-first-term.pdf`
- Rules kept: only PUBLISHED sheets appear (status filter in the query), tenant scoping via `get_for_school_or_404`, teacher needs an assignment for the pupil's class, parent/bursar 403 — all covered by 3 new tests (`apps/results/test_views.py`: real `%PDF-` magic + disposition, unpublished → still a valid PDF with the no-results note, parent 403 + foreign school 404)
- `report_card.html` gained a "Download PDF" button; a separate "PDF" button on published sheet rows was removed at the owner's request (commit `80a01cc`) — the office opens the Report card first, the PDF download lives inside it; WeasyPrint/fontTools loggers set to WARNING in `config/settings/base.py` (the font-subset spam was drowning the console); CSS rebuilt (now minified, hence the big output.css diff)
- WeasyPrint prints a one-time deprecation warning about HarfBuzz-Subset — harmless; will be handled at deployment
- Live check: generated `report-card-sample.pdf` from the pilot school's two published sheets via the dev DB test client

### Workflow notifications at every result step (2026-10-29, 342 passed)
- Owner verified the send-back note live and asked for notifications across the whole workflow. New rule (owner approved): each action tells the OTHER side — who acts next or who is waiting
  - `submit_sheet` (teacher) → all active owner/admin memberships: "Mathematics result submitted for review" + link (new `office_memberships(school)` helper in `apps/notifications/services.py`)
  - `review_sheet` admin → the sheet's submitter: "reviewed, awaiting approval"
  - `approve_sheet` admin → the submitter: "approved, can be published"
  - `publish_sheet` admin → the submitter + assigned teacher(s) (dedup combined): "published, report cards ready"
  - The acting admin never gets their own note; when an admin submits a sheet themselves they are skipped too
- `_advance` grew `note_verb`/`recipients`/`note_body` params so the three step-services share one notify block; classes label in titles moved to `_class_label(sheet)` (reused by send-back)
- No model/migration changes; no template changes
- Tests `apps/results/test_services.py` +3 (submit pings the office not the teacher; a full walk yields 5 notes with the right recipients per kind; a school B admin gets nothing and the school A office gets the submit note). Updated 1 old test (send-back scenario now also shows the submit note)

### Session close (2026-10-29) — where to resume
- Commits this session: `3061ee7` (T12c results pages), `12bf745` (submit_sheet FK fix), `9e8ff8c` (send-back notification + notifications app). 339 tests passing, checks clean, CSS rebuilt
- Owner verified live during the session: they hit the submit bug in the browser (fixed + regression test); the rest of T12c/T12b is STILL DONE (unverified)
- Resume point: owner browser verification of T12c + notifications, then T12d PDF report cards (WeasyPrint) — details in "Next task" above

### Send-back notification + notifications foundation (2026-10-29, 339 passed)
- New app `apps/notifications`: `Notification` (ValidatedSchoolModel: recipient Membership, kind `<area>.<verb>` like audit, title, body, optional url, is_read, index on school+recipient+is_read); migration `notifications.0001` applied
- `services.py`: `notify_memberships(request, recipients, kind, title, body, url)` — deduplicates, skips the actor, refuses memberships of another school; `unread_count(request)` for the bell
- Hooked into `apps/results/services.py` `send_back`: on the same transaction the assigned subject teacher(s) (via the new shared `teaching_assignments_for_sheet(sheet)` helper) plus the sheet's previous submitter are notified — "Mathematics result sent back (Primary 3 A)" with body + link to the sheet. The actor (admin) never receives their own back-action
- `ensure_can_edit_scores` refactored onto the same helper so score-entry scope, results-home teacher listing and send-back recipients use ONE rule (no more triple-duplicated Q logic)
- Views: `/notifications/` list (own notes only, 50 latest, mark one read / mark all read), added `membership_required` decorator in `apps/schools/permissions.py` (any role); context processor `unread_notifications` for the top bar
- Templates: bell button with red unread badge next to Log out in `base.html`; `templates/notifications/list.html` (New/Read chips, Open link to the sheet, print-safe reuse of shared components); nav item "Notifications" for every role
- Tests: apps/notifications/test_services.py (4: actor skipped, dedup, cross-school skipped, count per membership), test_views.py (6: login, own-only, badge clears, cannot mark another member's, mark all, foreign id no crash); results test_services.py +2 (send_back notifies the assigned teacher with title/url/not the admin; a non-teacher submitter also receives one)
- No results-model changes; the email/push/SMS channel stays FUTURE (today it is the in-app bell only)

### Fix: submit_sheet crashed on the live flow (2026-10-29, 327 passed)
- Owner found the bug in the browser: `ValueError: Cannot assign "5": "SubjectResult.student" must be a "Student" instance`. `submit_sheet` looped `values_list("student", flat=True)` and fed the raw integer into `_recompute_student`, which assigns it to the `SubjectResult.student` FK
- Fix: fetch `Student.objects.for_school(sheet.school).filter(pk__in=student_ids)` and recompute per instance (`apps/results/services.py`); caught late because all service tests happened to pre-create results through `save_score` — new test `test_submit_grades_pupils_whose_scores_were_created_directly` reproduces the bare `Score.objects.create` path (percentage 75.0, grade A)

### T12c Results pages (2026-10-29, 326 passed)
- New `apps/results/urls.py` (namespace `results`), `apps/results/views.py`, `templates/results/home.html`, `sheet.html`, `report_card.html`; nav entry "Results" (owner/admin/teacher) in `apps/core/navigation.py`; `config/urls.py` adds `results/`
- Home: term picker reuses new `apps/academics/selectors.py` helpers `session_periods` + `current_or_last_period` (previously duplicated inside fees views — fees can switch to them later); teacher listing uses the same assignment rule as `ensure_can_edit_scores` (class-wide assignment also shows section sheets)
- Sheet page: score-entry form is one form per pupil row (values post as `score_<component_pk>`); post-submit states show the `weights_snapshot` captured at submission with live-score lookup by component name, so later config changes cannot distort what was graded; score inputs only on DRAFT; published sheets get a per-pupil "Report card" link
- Workflow buttons: submit visible to the assignee on draft; review/approve/publish/send-back manager-only (403 via decorator, service re-checks); every POST action goes through `role_required` + the service's own `require_role`
- Report card: published sheets only (status filter in the query, never a display filter); shows per-subject breakdown (component), total, %, grade, remark, the grading-scale legend from `scale_snapshot`, and the mean of subject percentages; printable (print button + `print:hidden`), like the fee receipt
- Access decisions: teacher must have a TeacherAssignment for the pupil's class (section matching) to open a report card; parent/bursar get 403 for now — parent portal comes later; report-card teacher check is view-level only
- Tests `apps/results/test_views.py` (21): login/parent/bursar 403, admin home lists sheets, teacher sees only assigned subjects, class-wide covers section sheets, teacher 403 on foreign sheet, draft shows inputs / submitted does not, admin saves a row (Score + SubjectResult + audit), over-max friendly message, foreign pupil refused, teacher fills + submits, edit after submit refused, teacher cannot review/approve/publish, admin walks to PUBLISHED, approved sheet cannot be sent back, published sheet links report cards, report card shows 75.0 + scale legend, ignores unpublished sheets, cross-school 404, parent 403
- No migrations; `check` and `makemigrations --check` clean; CSS rebuilt

### Session close (2026-10-28)
- T12a verified by owner; pilot results config seeded; T12b services built (305 passed); T12c prepared (`components_for_sheet` made public, 48 results tests pass). Pushing to GitHub; T12c pages continue next session.

### T12b Results services (2026-10-28, 305 passed)
- `apps/results/services.py`: `save_score`, `submit_sheet`, `review_sheet`, `approve_sheet`, `publish_sheet`, `send_back`; helpers `ensure_can_edit_scores` (teacher needs a TeacherAssignment for the sheet's session/class/subject; class-wide assignment covers section sheets), `_applicable_components` (school-wide + class level), `_active_scale` (first active scale of the session), `_recompute_student` (weighted percentage, total, grade, `scale_snapshot`)
- Rules: edits only on DRAFT (send back first after submission); submit requires every scored pupil to have every applicable component (stops inflated partial percentages); grade lookup = highest boundary ≤ percentage; workflow advance owner/admin only, strict order; send_back from submitted/reviewed only
- Audit actions: `results.score_saved` (with previous value), `results.sheet_submitted`, `results.sheet_reviewed`, `results.sheet_approved`, `results.sheet_published`, `results.sheet_sent_back`
- Tests `apps/results/test_services.py` (24): role matrix (assigned/unassigned/wrong-subject teacher, parent/bursar, owner/admin), section vs class-wide assignment, cross-school refused, max-score and level-scope refusals, recompute on resave (66.7 B → 96.7 A), submit completeness, snapshot contents, workflow order enforcement, teacher cannot review/publish, send-back rules, boundary math (86.0 → A)
- Bugs caught by tests: aliasing bug — `score = previous` then `score.value = new` mutated `previous` before the audit line, so `previous` logged the NEW value (fixed by capturing `previous_value` first); audit timestamps within the same second make `.latest()` unstable in tests (order by `-id`)
- No migrations. Note: `sheet.reviewed_by` is a Membership, so tests use `.role` on it

### Pilot results config seed (2026-10-28, T12a verified by owner)
- Owner verified T12a (browser + tests: 284 passed). Filled the pilot school's results config by script so the owner can feel it without manual entry:
  - Grade scale "Primary Grading Scale" (2026/2027): A 70 Excellent, B 60 Very Good, C 50 Good, D 45 Fair, F 0 Needs improvement
  - Assessment components (school-wide, all levels): First Test 20/20, Second Test 20/20, Examination 60/60 (classic 40% CA + 60% exam; editable in admin)
  - 11 draft ResultSheets (First Term 2026/2027) — one per subject for Primary 1 A
  - 33 Scores on the Mathematics sheet for its 11 pupils (seed 42, no pupil below 40% of a component); totals/grades left empty on purpose — computing them is T12b
- Note: a pre-existing "WAEC" scale (owner's admin experiment) contains a boundary labelled "70" from 50% — harmless, owner may delete it in admin
- Seed script (throwaway, in temp): no audit entries, like the earlier pupil seed; NOT real school data — replace before live use

### T12a Results models (2026-10-28, 281 passed)
- New app `apps/results` registered in settings. Models (all `ValidatedSchoolModel`):
  - `GradeScale` per session (is_active archive flag) + `GradeBoundary` (grade label, min_percent 0-100, remark, optional points; unique label + unique boundary start per scale)
  - `AssessmentComponent` per session, school-wide by default or scoped to one Level; name, max_score, weight (positive)
  - `ResultSheet` per (period, class/section, subject) with 5-state workflow (draft/submitted/reviewed/approved/published), actor FKs (submitted/reviewed/approved/published_by) and `weights_snapshot` JSON captured at submission time
  - `Score` (sheet, student, component, value) — one per pupil/component, session must match the sheet's term, pupil must be in the sheet's class/section
  - `SubjectResult` (sheet, student) — computed total, percentage, grade label + remark + `scale_snapshot` JSON (TECH: snapshot of grading used)
- Migration `results.0001_initial` created and applied
- Tests `apps/results/test_models.py`: 24 tests — config uniqueness/percent ranges, tenant isolation (session/class/subject from another school rejected), sheet uniqueness incl. two sections, score rules, snapshots
- Side fix: `apps/fees/test_services.py::test_payment_date_cannot_be_in_the_future` was pinned to `TODAY = 2026-10-26`; once the real calendar passed the 26th it stopped testing the rule. Now computes the future date from `timezone.localdate() + timedelta(days=2)`
- Decisions (owner approved 2026-10-28): config per session (like fees); keep all 5 workflow states; ranking = per-school toggle; report card HTML first, PDF (WeasyPrint) in T12d
- Known issue: fees `CheckConstraint(check=...)` deprecation warnings still present (existing debt; new app uses `condition=`)
- Owner re-audit (2026-10-28) caught two bugs before they reached T12b: the `submitted_needs_submitter` check constraint was inverted (allowed submitted-without-submitter, blocked draft-with-submitter) — replaced with `submitted_or_later_needs_submitter` in migration `results.0002`; and nothing stopped a score from exceeding its component's max score — `Score.clean()` now rejects it. Added `admin.py` for manual verification and 3 more tests (27 in the app)

### T13 Finance complete (2026-10-26, 257 passed)
- T13a `apps/fees/models.py`: FeeItem (per session, charged per term / per session / optional), FeeItemPrice (amount per class), Invoice (number INV-xxxx per school, status unpaid/part_paid/paid, issue/due dates), InvoiceItem (description+amount snapshot so later fee changes never alter issued invoices), Payment (amount, method cash/transfer/POS/cheque, reference unique per school case-insensitive, received_by, paid_on). DB constraints: unique numbers/references, positive amounts, due >= issue
- T13b services: `create_fee_item`, `set_price` (owner/admin), `generate_invoices` (per term; skips pupils already billed, optional items never auto-billed, per-session items only in the term that starts the session; only active pupils; only classes with a price), `record_payment` (finance roles; atomic with select_for_update; idempotent on reference — same reference returns the same payment; refuses overpay, future dates, missing reference; updates status; audits `fees.payment_recorded`)
- T13c pages styled from the fees PNGs: Fees overview (Expected/Collected/Outstanding/Collection rate stat cards + per-class table, term picker), Fee structure (add item, set per-class prices, price tags), Invoices (search + class + status filters incl. Overdue, Generate invoices, totals via subquery annotations `item_total/paid_total/balance_due`), Invoice detail (items, balance, record payment form, payments with receipt links), Payments list, printable Receipt (school header, receipt no., previous/remaining balance, print button). Nav "Fees" for owner/admin/bursar
- Decisions: fee structure defined per session (schools can copy it for a new session later); receipts use reference as receipt number; Paystack/online payments stay FUTURE
- Bugs caught by tests on the way: annotation named `balance` collided with the property (renamed `balance_due`), double-counting Sum over items x payments (replaced with subqueries), forms.py missing SchoolClass import, previous-balance math
- Dev DB now has 73 First Term invoices (all active pupils) + one part payment FSS-RCPT-001 for owner demo; `django.contrib.humanize` enabled for ₦ thousands separators
- Known debt: `CheckConstraint(check=...)` deprecation warnings (Django 6) in fees models — switch to `condition=` later


### Attendance styled to the canvas (2026-10-26, 228 passed)
- Design canvas added to repo (62 screens + design system); workflow decision: style each module as we build it, tokens/components change in one place
- `static/src/input.css`: new tokens muted #475569, ok #15803D, bad #B91C1C, warn #B45309, info #1D4ED8; `status_chip.html` now uses them (with optional dot)
- Attendance home matches "Attendance overview.png": stat cards (Present %, Registers taken x of y, Absent), desktop table (Class, Teacher, Register chip Taken/Not taken, Present "n of m", Open/Mark actions), phone cards below md; day stats and per-register present counts computed from real data in the view
- Register page matches "Attendance register (phone).png": teal header band, Present/Absent/Late/Excused count chips, pupil cards with one 44px P/A/L/E square per status (filled green/red/amber/slate when active), remark input; instant save per tap kept (deliberate difference from canvas batch save), read-only shows chips
- Decision: statuses keep full words in read-only chips (design rule: never colour alone); canvas "Not marked" wording became "Not taken"
- Test wording updated ("Not marked" -> "Not taken"); live-checked with owner and teacher data


### Attendance permission: form teacher only (2026-10-26, 228 passed)
- Owner decision matches real school operation: the daily register is marked by the form teacher; subject teachers will get their own "my classes + subjects" score views in T12
- `ensure_can_mark` keeps only the ClassTeacher check; `_my_classes` in views returns only form classes (TeacherAssignment filter removed); service refusal message now `"Only the form teacher of this class or section can mark its register."`
- New test: a subject teacher who is not the form teacher is refused (and no register/audit is created)
- Live check: mrs_ogunleye (2 form classes, 7 subject assignments) now sees only Primary 1 A and Primary 6 A on the Attendance home


### T10c Attendance pages (2026-10-26, 227 passed)
- URLs `/attendance/` home, `/attendance/open/` POST, `/attendance/registers/<pk>/` page, `/attendance/registers/<pk>/mark/` POST
- Home: grid of classes/sections for a chosen day (owners/admins see all classes; teachers see only their form classes and the classes whose subjects they teach), day picker, Marked/Not-marked chips, Open register buttons; future days cannot be opened
- Register page: pupils with surname first, one-tap status buttons (four small POST forms), remark column text, daily summary chips; outside the current session the page is read-only
- Nav entry "Attendance" (owner, admin, teacher); `templates/attendance/home.html` and `register.html` reuse shared components; `static/css/output.css` rebuilt
- Tests 9 view tests (login, 403 parent, admin opens, teacher class filtering, mark absent with remark, cross-school pupil refused, future day refused, read-only view). Live shell check: admin home shows 9 marked registers for today (seed data), teacher home shows own classes only
- Owner should next look in the browser; a day with no register (e.g. change the picker) shows Not-marked chips to try opening one

### T10b Attendance marking services (2026-10-26, 218 passed)
- `apps/attendance/services.py`: `open_register` (owner/admin any class; a teacher only their own class or section; creates the register once per day and fills every pupil with Present; re-opening returns the existing register), `mark_student` (create or change one pupil's line, audit shows previous and new status; refuses pupils of other classes/sections; old-session registers are read-only)
- Permission rule newly agreed: a teacher may mark if they are the CLASS TEACHER (form teacher, with section match) OR a SUBJECT TEACHER of that class in the current session; owner/admin always can
- `conftest.py`: `make_request` now accepts an existing membership (backward compatible)
- Tests `apps/attendance/test_services.py` (10): role matrix (teacher assigned/unassigned, parent/bursar refused, admin allowed, cross-school refused), idempotent open, audit entries, cross-class pupil refused, old-session lock
- No migrations; all checks clean

### T10a Attendance data model (2026-10-26, 208 passed)
- New app `apps/attendance`: `AttendanceSession` (the daily register: class plus optional section, date, session, optional term, the member who opened it; unique per class/section/day per session; dates must fall inside the session and the chosen term) and `AttendanceRecord` (one line per pupil: present/absent/late/excused plus remark, unique per pupil per register)
- Rules in `clean()`: related records same school, section belongs to its class, register date inside session/term; foreign-school pupils refused; indexes on school+date etc.
- Tests `apps/attendance/tests.py` (9): one register per day, per-section split allowed, per-school independence, one line per pupil, tenant isolation, date bounds, all four statuses
- Deferred on purpose: percentages/statistics (T10c), teacher-permission checks (T10b services), auto-remaining-absent policy (school decision)

### T9c Student pages and a history bug fix (2026-10-26, 199 passed)
- `apps/students/forms.py`: StudentForm (create with admission number), StudentDetailForm (edit; admission number locked), GuardianForm (only that school's parents, excludes already-linked)
- `apps/students/views.py`: list with q/status/class filters and pagination (25/page), create, edit, detail, status (POST only), move, guardian add/remove. All owner/admin only, thin views over services
- URLs `/students/...`; nav entry "Students" for owner and admin; templates `students/student_list.html`, `students/student_detail.html` reuse the shared components
- Bug fixed in service: creating or moving a student in a school with no current session no longer crashes (history row is skipped until a current session exists)
- 13 view tests; `static/css/output.css` rebuilt; live check: list 200 with pagination, detail/edit/create 200, teacher 403, foreign school 404
- Next: UI agent may restyle the students screen set with the design canvas

### T9b Student services (2026-10-26, 186 passed)
- `apps/students/services.py`: `create_student` (admission number friendly message, auto class-history row for the current session), `update_student` (audit shows old and new values), `set_student_status`, `move_student` (updates history row in the same transaction), `add_guardian` (Parent role enforced, only one primary guardian per student), `remove_guardian`
- All services: owner/admin only via `require_role`, school from the request, other-school records refused via `ensure_owned`, audit entry in the same transaction
- Tests: `apps/students/test_services.py` (10). Suite: 186 passed; `check` and `makemigrations --check` clean

### Pilot school student seed (2026-10-26)
- 72 placeholder pupils filled for Five Star Model School (12 per class, Primary 1-6, admission numbers FSS/2026/001-072, Yoruba names, Saki addresses, session-appropriate birth dates, sections assigned, StudentClassHistory rows for 2026/2027)
- Fixed period typo "Firsr Term" to "First Term" and made First Term the current period (was wrongly Second Term in October)
- IMPORTANT: these are realistic placeholders, not the real school register; must be replaced with the school's actual pupil list before live use
- Shell seeding writes no audit entries (no request context); acceptable for seed data

### T9a Students data model (2026-10-26, 176 passed)
- New app `apps/students` (in INSTALLED_APPS): `Student` (names, sex, date of birth, address, admission number unique per school ignoring case, status: active/graduated/withdrawn/suspended/transferred, current class and optional section), `GuardianLink` (student + parent Membership, relationship mother/father/guardian, is_primary flag, unique per student, guardian must have Parent role in that school), `StudentClassHistory` (student + session + class + optional section, one row per session)
- Rules in `clean()`: section belongs to its class, related records must be from the same school; all FKs are PROTECT; indexes on school+status and school+names
- Deferred on purpose: photos (T20), promotion logic, auto-generated admission numbers (stored string for now)
- Admin registered with school/status/class filters; tenant isolation tests added (school A cannot see school B students, foreign class/section/guardian refused)
- Files: `apps/students/main models.py`, `apps/students/admin.py`, `apps/students/tests.py`, migration `students.0001_initial`
- Test result: 176 passed; `makemigrations --check` clean; `manage.py check` clean

### School profile fields and real data (2026-10-26, 165 passed)
- `apps/schools/models.py`: `School.SchoolType` choices (primary, jss, ss, mixed; default primary) and optional `country`, `state`, `lga`, `town` CharFields
- Migration `schools.0002_school_country_school_lga_school_school_type_and_more` applied
- `apps/schools/admin.py`: fieldsets (basic/contact/location/status), `school_type` in list display and filters
- `apps/schools/tests.py`: 3 new tests (default type, JSS type accepted, location fields saved). Suite: 165 passed
- Real data filled via shell for Five Star Model School (address 12 Isale Taba Road, phone, email, town Saki, LGA Saki West, Oyo State, Nigeria); other schools left as they are
- Manual check: admin change page renders with all fields and saved values (status 200)

### T8b-2 Views for classes and subjects (verified: 162 passed on 2026-10-26)
- Owner ran the full suite: 162 passed (13 classes view tests, 8 subjects view tests included)
- Codes and docs reorganized: root now holds `AGENTS.md`, `PROJECT_STATE.md`, `Requirements.md`; older document copies moved to `ARCHIVE/` (NEW CHNAGE copy, RULES copies, root duplicates). Nothing deleted
- T8b-2 code still needs to be committed and pushed (OpenCode session)

### T8b-2 Views for classes and subjects (code as provided)
- Forms scoped to the school (a foreign id is simply not a valid choice), thin function views for owner and admin only, POST-only actions, messages for results
- URLs: `/classes/` (list, new, detail, edit, toggle, sections, class teacher) and `/subjects/` (list, new, edit, toggle, class add and remove, assign and unassign teacher)
- Plain Tailwind templates using the shared components; OpenCode restyles them from the design canvas
- `apps/core/navigation.py` now lists Classes and Subjects for owner and admin; `apps/academics/selectors.py` (`current_session`)
- Tests: `apps/classes/test_views.py` (13), `apps/subjects/test_views.py` (8). Expected total: 162
- Note: `apps/classes/views.py` imports from `apps/subjects` for the combined class detail page (views only, models stay one-directional)

### T8b-1 Services for classes and subjects (verified: 141 passed; the subjects service tests are 11, not 12)
- `apps/schools/service_helpers.py` (`ensure_owned`, `save_or_explain`), `require_role` and `MANAGE_STRUCTURE_ROLES` in `permissions.py`
- `apps/classes/services.py`: create_class, update_class, set_class_active, add_section, assign_class_teacher (plus the seed)
- `apps/subjects/services.py`: create_subject, update_subject, set_subject_active, add_subject_to_class, remove_subject_from_class, assign_teacher, unassign_teacher
- Rules: only owner and admin may change structure; school always comes from the request (never from client input); objects from another school are refused; every change writes an audit entry in the same transaction; nothing is deleted except an unused class-subject link
- Tests: `apps/classes/test_services.py` (12), `apps/subjects/test_services.py` (12), `conftest.py` gets `make_request`. Expected total: 142

### T8a Classes and subjects data model (verified: 118 passed)
- New apps `apps/classes` (Level, SchoolClass, Section, ClassTeacher, `seed_standard_structure`) and `apps/subjects` (Subject, ClassSubject, TeacherAssignment)
- `apps/schools/models.py`: `SchoolOwnedModel.ensure_same_school(...)` and abstract `ValidatedSchoolModel` (runs `clean()` on every save)
- Rules in the database: names unique ignoring case per school, one order number per school, one class teacher and one subject teacher per class/section per session (null-safe constraints)
- Rules in `clean()`: related records must be from the same school, teachers must have the Teacher role, a class can only be assigned subjects it takes
- Root `conftest.py` with shared fixtures. Tests: `apps/classes/tests.py` (14), `apps/subjects/tests.py` (10). Expected total: 118

### H6 GitHub Actions (in progress)
- `.github/workflows/tests.yml`: Python 3.11, PostgreSQL service, installs `requirements/dev.txt`, runs `makemigrations --check` and `pytest`
- Requires `django-axes` pinned in `requirements/base.txt` and the repository pushed to GitHub

### Test speed-up and H5 Logging (verified by owner)
- `config/settings/test.py` (development settings plus MD5 hasher, tests only); `pytest.ini` points to it. The full suite took 4 min 34 s with 92 tests
- `LOGGING` in `base.py` (console handler, `LOG_LEVEL` from env); tests in `apps/audit/test_resilience.py` (2). Expected total: 94

### H3 Audit log foundation (verified: 92 passed)
- New app `apps/audit`: `AuditLog` (school, actor, actor_label, action, target, metadata, ip_address, created_at); entries cannot be updated or deleted (model and queryset block it); `for_school()` for tenant scoping
- `audit.services.record(request, action, target=..., **metadata)`; login and logout recorded by signals (signal failures never block login)
- Admin is read-only. Tests: `apps/audit/tests.py` (10). Expected total: 92
- Convention: action names are `<area>.<verb>`, for example `student.created`, `result.published`, `payment.recorded`; business actions call `record()` inside the same transaction

### H2 Login attempt limiting (verified: 82 passed)
- `django-axes` installed and pinned in `requirements/base.txt`; backend, middleware (last), settings (5 failures, 15 minutes, lock by username plus IP, reset on success); migration applied
- `templates/accounts/locked_out.html`; tests in `apps/accounts/test_lockout.py` (4). Expected total: 82
- Lockout responds with HTTP 429. Tests must use `force_login` or the login view, never `client.login(...)` (axes needs a request)
- To revisit at deployment (T18): proxy IP settings (`AXES_IPWARE_PROXY_COUNT`) for Render, and HSTS subdomains (W005)

### H1 and H4 Backend hardening (verified: 78 passed)
- `config/settings/production.py` (HTTPS redirect, secure cookies, HSTS from env, allowed hosts from env); `.env.example` updated
- `apps/schools/lookups.py` (`get_for_school_or_404`), `SchoolScopedMixin`; `RoleRequiredMixin` added to `permissions.py`
- Tests: `apps/schools/test_lookups.py` (9), `config/test_production_settings.py` (1). Expected total: 78

### U2 Shared components and error pages (verified: 68 passed)
- `static/src/input.css`: `.field` styles for form inputs
- Components in `templates/components/`: page_header, stat_card, status_chip, empty_state, form_field, pagination
- Error pages: `templates/403.html`, `404.html`, `500.html` (500 is standalone so it cannot fail)
- Tests: `apps/core/test_components.py` (10). Expected total: 68
- Modules from T8 on use these components; existing pages unchanged

### U1 App shell (verified: 58 passed)
- `apps/core/navigation.py` (single nav list with role filter), `apps/core/context_processors.py` (`shell`: nav items and current period, school-scoped), registered in settings
- `templates/base.html` rebuilt: skip link, top bar with school and current period, role-aware sidebar (desktop), `<details>` menu (mobile), flash messages partial
- New partials: `templates/partials/nav_items.html`, `templates/partials/messages.html`
- Tests: `apps/core/test_shell.py` (5). Expected total: 58
- Rule: each module adds its own line to `NAV_ITEMS` when its page exists, so there are no dead links

### U0 Brand palette on real templates (verified by owner)
- `static/src/input.css`: `@theme` tokens (brand-50, brand-600, brand-700, page, ink, line) and a focus-visible outline
- Templates: indigo, slate-50, slate-800 and ring-slate-200 replaced by the tokens; header border colour set explicitly (Tailwind v4 default is currentColor)
- No Python, models or tests changed. Expected tests: 53

### T7c Password reset (verified by owner)
- Django built-in reset views under `accounts/password-reset/` and `accounts/reset/...` with own templates; email via console backend in development
- Users without an email cannot self-reset; a school admin or Django admin resets them (admin screen later)
- `PASSWORD_RESET_TIMEOUT` set to 3 hours
- Tests: `apps/accounts/test_password_reset.py` (4). Expected total: 53
- Note: the design canvas "Forgot password" screen asks for a username; the built version asks for an email. Canvas to be updated.

### T7b Login, logout, school chooser, dashboard landing (verified: 49 passed)
- Added `apps/schools/selectors.py` (`active_memberships`), refactored middleware to use it
- Settings: `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`
- URLs: `accounts/login/`, `accounts/logout/` (POST only), `school/choose/`, `dashboard/`
- Views: `core.dashboard`, `schools.choose_school` (only accepts the user's own membership; non-numeric IDs handled)
- Templates: login, choose_school, dashboard, no_access; header with login/logout
- Tests added: `apps/accounts/test_login.py`, `apps/core/tests.py` (replaced), `apps/schools/test_choose_school.py`
- Migrations: none. Expected tests: 49
- Known issue: no login attempt limiting yet (planned T16)

### T7a Tailwind, base layout, home page
- `core` app, `templates/base.html`, `templates/core/home.html`, Tailwind standalone CLI (`tailwindcss.exe`, git-ignored), `static/src/input.css` to `static/css/output.css`
- Rebuild CSS after template changes: `.\tailwindcss.exe -i static/src/input.css -o static/css/output.css`

### T6 Active school and role check
- `ActiveSchoolMiddleware` sets `request.membership` and `request.school`; only the user's own active membership in an active school is accepted
- `role_required(*roles)` decorator in `apps/schools/permissions.py`
- Tests in `apps/schools/test_active_school.py` (12). Expected total: 33

### T5 AcademicPeriod
- Model with constraints (unique name and order per session, one current per school, end after start), `clean()` for same school and dates inside session
- 21 tests passed

### T4 Tenant base model and AcademicSession
- `SchoolQuerySet.for_school()`, abstract `SchoolOwnedModel`, `AcademicSession` with constraints, isolation tests

### T3 School and Membership
- `School` (slug unique, `is_active`), `Membership` (unique user+school+role, `PROTECT` on school)
- 7 tests passed

### T2 Custom user
- `accounts.User` extends `AbstractUser` with optional `phone`; `AUTH_USER_MODEL = "accounts.User"`
- 3 tests passed

### T1 Skeleton
- Django 5.2.17, Python 3.11.8, split settings, `.env`, PostgreSQL, pytest, `.gitignore`

## Design
- Design canvas (about 62 screens, ordered like the real app): https://claude.ai/artifact/6hL8FbNod8j25sAPp91am5
- Locked palette: primary teal #0F766E, deep teal #115E59, light teal #CCFBF1, text #0F172A, background #F4F6F3, white cards, borders #E2E8F0. Status colours only for meaningful states; amber for money owed.
- Font: Public Sans. Mobile-first, 44px touch targets, every status has a word.
- The real Django templates still use indigo/slate and must be moved to the palette (T19).
- Ovidi's theme colour is orange, so teal keeps us visually distinct. Schola, Termwise, SchoolBase are references only.

## Decisions
- **Free-tier performance (2026-12-09):** measured, not assumed — the first request after idle took **80.5 s** while the same pages warm take **0.2-0.4 s** (`/health/` 0.44 s, `/accounts/login/` 0.24 s, `/` 0.22 s). The app is fast; Render Free sleeps after 15 min idle (~1 min wake) and Neon after 5 min. Ruling: keep the free tier (the owner's no-monthly-bill decision) and use **UptimeRobot** — a **10-minute** ping to a **static** file (`/static/css/output.css`, served by WhiteNoise with no database or session access, so **zero Neon compute**) keeps the Render container awake, plus a **60-minute** ping to `/health/` that proves Django and Postgres really work. **A `/health/` ping every 5-10 min is forbidden**: Neon scales to zero only after 5 min idle, so it would stay awake 24/7 — 182 CU-hours (91 at 10 min) against a 100 CU-hour free budget — and Neon suspends the compute when the quota runs out, taking the site down until the next month
- Live pilot data (2026-12-04): the live Neon database was seeded from the local dev database, **filtered to Five Star Model School only**, so the owner can log in on Render with the accounts and passwords he already knows. The three test schools stay local. Documents are re-uploaded on live; the 4 seeded test payments travel as-is by owner decision (see Known issues)
- Brand name: **Skulmark** (owner chose 2026-11-26 after a domain and market check; "school + marks"). Rejected "Eduvello" because of its closeness to the live Nigerian competitor Eduvella
- UI will be built by the owner with OpenCode from the design canvas, following `AGENTS.md` section 12; the backend (models, logic, security, tests) stays with the main agent
- Login plan (T7e): password for daily login with phone or email; codes only for activation and reset; each user chooses email or SMS; SMS costs about N6 to N7 each, so limits per number and credits per school
- Student logins are not in the first version; parents see their children's data
- Profile and logo photos are changed by tapping a pen icon badge on the picture (design rule)
- Each school gets a public home page on its own subdomain; built after the core modules (owner agreed)
- Photos: Student.photo for students, User.photo for teachers and parents; children's photos never on the public page without parental permission
- Pupil photo permission is one class-level rule (`ensure_photo_permission`): owner/admin any pupil, a teacher only as form teacher of that class/section in the current session. The register page asks once for the whole class; every upload re-checks. After an upload the actor returns to a validated same-site `next` (the register), else the pupil page
- Photos are stored resized (JPEG, longest side ≤512 px) under a fresh key per upload; nothing is ever served from a public bucket. **Development** serves `MEDIA_ROOT` at `/media/` because `config/urls.py` adds it inside `if settings.DEBUG` — production serves the private B2 bucket through 1-hour signed URLs, and documents stay behind their permission-checked download view
- **Public school pages (2026-12-17, T21a):** every active school's public site lives at **`/schools/<slug>/`** now — works on localhost and on the Render address without buying a domain. When a domain exists, set `PUBLIC_BASE_DOMAIN` (e.g. `skulmark.com`) and `<slug>.skulmark.com` is rewritten by `PublicSubdomainMiddleware` to the same views and templates; reserved subdomains (`www`, `admin`, `api`, ...) are never school slugs, and `<slug>.localhost` works in development only when `DEBUG=True`. Unknown or inactive schools return 404. The public page shows only school-entered text, optional website photos and **aggregate real counts** (active students, active teachers, active classes, active levels → programmes); never pupil/guardian/staff records or pupil photos. Sections with no data are hidden
- **Website photos** use the same Pillow validation as profile photos but keep up to **1600 px** on the longest side (`WEBSITE_PHOTO_MAX_SIDE`, profile/pupil faces stay ≤512 px), are re-encoded to JPEG, stored under `photos/website/hero/` and `photos/website/about/` with a fresh UUID name per upload, and are editable only by owner/admin via `/website/`; changes are audited as `website.settings_updated`
- **T21 split (2026-12-17, agreed with owner):** T21a public page foundation (done); T21b gallery; T21c news via a `NewsPost` model with a public-only manager; T21d public admissions info page for "Apply now" — no online application form for now. T21d stores the school's admissions text in one `School.admissions_text` field edited on `/website/`; the page itself adds the current-session status, configured class list and office contact
- Login by username; email and phone optional (parents may have no email)
- Shared database, `school` foreign key on every school-owned record, explicit `for_school()` scoping (not automatic hidden filtering)
- Access through `Membership` (user, school, role); a person can hold several roles or schools
- Academic sessions and periods are data, so schools can use terms or semesters
- Schools and in-use configuration are deactivated or archived, not deleted
- Tailwind via standalone CLI (works offline, no Node.js)
- `apps/` folder for all feature apps; `core` app for pages that belong to no module

## Known issues and technical debt
- **T21 is complete and owner-verified (2026-12-17).** Public home page (T21a), gallery (T21b), news (T21c) and admissions info page (T21d) were all checked in the browser. `PUBLIC_BASE_DOMAIN` stays empty until a domain is bought — `/schools/<slug>/` works without it
- **RESOLVED 2026-12-16 by T20c — the form-teacher photo permission has a page now.** The attendance register shows the avatar + pen badge on each line for the form teacher (and the office), and an upload returns to the register. History: on 2026-12-15 the only badge was on `students:detail`, which is `@manager_only`, so the teacher permission was enforced but unreachable
- **The owner's PC cannot reach Render's edge (2026-12-15, open).** `skulmark.onrender.com` and `dashboard.render.com` both resolve to `216.24.57.16 / .18`, and TLS to those two addresses fails from that machine while `render.com`, `api.render.com` and the rest of the internet work. DNS is clean (Google DoH agrees), the app is healthy (verified from outside), so this is the network path, not the code. **Pilot risk: if this is the school's own ISP, the school and its parents cannot open the app either** — must be confirmed from another network before the pilot depends on it
- **The UptimeRobot keep-alive is not holding the site awake (2026-12-15, open).** The service was asleep at 00:24 UTC and woke only because a request arrived. Monitor 1 (static file, 10 min) should prevent that; check the monitor's state and URL. If it is off, every first visitor pays the ~60-80 s cold start
- **Replacing a photo leaves the old file orphaned (2026-12-15).** Each upload gets a new key on purpose (a stale URL would keep showing the old face), but nothing deletes the previous object from storage. Profile photos are tens of KB and website pictures up to 1600 px are still modest, so this is accepted for now; a cleanup command can sweep `photos/` for keys no row references
- **Free-tier ceilings are close, by design.** One always-awake Render service burns ~730 of the workspace's **750 instance hours/month**, so adding a *second* free web service would suspend both until the next month. Neon Free gives **100 CU-hours/project/month**; only the hourly health check is allowed to touch the database (see Decisions). The permanent fix for both is Render Starter ($7/mo) — deliberately not taken yet
- **`start.sh` does `collectstatic` and `migrate` on every cold boot**, which is part of the 80 s wake (Render's own "about a minute" plus that work). Moving `collectstatic` into the Dockerfile build would cut it, but **Docker is not installed on the PC**, so the image cannot be built or tested locally and a broken build would be discovered only on Render. Deferred on purpose; revisit if cold starts stay a complaint
- **Live data carries 4 synthetic payments** (`FSS-RCPT-001..004`, ₦250,000) seeded for the bursar dashboard on 2026-10-26 and 2026-11-16. Owner chose to copy them to Neon on 2026-12-04. They must be corrected with an audited adjustment (never deleted — financial history is append-only by design) before the school starts real bookkeeping, or the four affected pupils will read as settled
- **Live has no documents** — the 2 local documents were not copied because their files sit in the local `media/` folder, not in B2. Re-upload them through the live Documents page
- **Seeding a live database**: `loaddata` is unusable from this PC (one INSERT per row over a ~190 ms link); use PostgreSQL `COPY` with `sqlsequencereset` and a temp-table timestamp fix — procedure in the DEPLOY.md appendix
- No API tokens were copied (none existed locally); issue them on live when a device needs one
- `apps/fees/views.py` keeps its own `_current_period`; the shared helpers now live in `apps/academics/selectors.py` (`session_periods`, `current_or_last_period`) — fees can switch to them in a later cleanup
- `apps/attendance/services.py` still carries its own `_section_overlap` form-teacher query; `apps/classes/selectors.py::is_form_teacher` is the new shared version (used by pupil photos). Attendance can switch to it in a cleanup — not changed mid-task to avoid touching a verified module for no gain
- Report-card access for teachers is one rule for now (any assignment for the pupil's class); per-subject scoped report-card access can be tightened if the owner wants it
- Report card shows the mean of subject percentages; class position/ranking is now built behind `School.show_ranking` (default off; owner can enable per school in admin)
- Login attempt limiting is in place (H2 verified); proxy IP settings (`AXES_IPWARE_*`) still to be set at deployment (T18)
- Platform super admin has no dedicated permission helper or screens; uses Django admin
- `bulk_create()` and `.update()` skip `AcademicPeriod.clean()`; use normal saves or forms
- Student logins are not built (no student portal); `Membership.Role.STUDENT` exists but is unused by any page
- Brand name is **Skulmark** (chosen 2026-11-26); still hard-coded as literal text in 5 places in `templates/base.html` and in the public footer (T21a) — move it to a settings value / context processor when convenient
- Domains `skulmark.com` and `skulmark.app` were free when checked (2026-11-26) but not yet purchased; `.ng` / `.com.ng` unverified
- Seed data for testing is planned (CSV files and a management command)

## Current project structure
```
SCHOOL_SAAS/
  manage.py, pytest.ini, .env, .env.example, .gitignore, tailwindcss.exe
  AGENTS.md, PROJECT_STATE.md, REQUIREMENTS.md
  config/ (settings/base.py, settings/development.py, urls.py, asgi.py, wsgi.py)
  apps/
    accounts/   custom User, login urls
    schools/    School, Membership, SchoolOwnedModel, middleware, permissions, selectors, choose-school view
    academics/  AcademicSession, AcademicPeriod
    portal/     parent portal (My children, child page)
    core/       home, dashboard
  templates/    base.html, accounts/, schools/, core/
  static/       src/input.css, css/output.css
  requirements/ base.txt, dev.txt
```

## Commands (Windows PowerShell, from the project root)
```
.venv\Scripts\activate
python manage.py runserver
pytest
python manage.py makemigrations
python manage.py migrate
.\tailwindcss.exe -i static/src/input.css -o static/css/output.css
```
