# REQUIREMENTS

Living checklist for the School Management SaaS. Tick items only when built **and tested**.
Types: **REQ** = product requirement, **TECH** = implementation rule, **FUTURE** = later idea (not MVP).

## 1. Product

- REQ: Multi-school SaaS for Nigerian primary and secondary schools.
- REQ: Pilot school (Saki, Oyo State) currently runs Primary 1-6. System must also support JSS 1-3 and SS 1-3, activatable later without rebuilding.
- REQ: Student population can grow continuously (hundreds to thousands).
- REQ: Everything school-specific is configurable by the school (classes, sections, subjects, sessions, periods, fee items, grade scales, assessment components, student/teacher fields). Nothing hard-coded.
- REQ: Ovidi is a benchmark only. Never copy its code, branding, UI, text or database.

## 2. Roles (server-side enforced)

- [ ] Platform Super Admin (not the same as a school admin) — NOT BUILT. No platform-level role exists yet; only per-school roles in `Membership.Role`
- [x] School Owner — DONE: `Membership.Role.OWNER`, enforced by `@role_required`/`require_role`; owner-only surfaces include audit log, documents upload, admissions, configuration
- [x] School Admin — DONE: `Membership.Role.ADMIN`, same enforcement path as owner across every manager view and service
- [x] Teacher (only authorized classes/subjects) — DONE: `TeacherAssignment` per session; score entry, timetable and "My timetable" all derived from assignments, never trusted from the client
- [x] Bursar/Accountant (finance access only) — DONE: `Membership.Role.BURSAR`; finance pages and the bursar dashboard, refused on academic/config pages
- [x] Parent/Guardian (one account, multiple children, own children only) — DONE (verified) 2026-10-30: office creates parent accounts; "My children" + child page (published results + fee balances, read-only); report card HTML + PDF via GuardianLink; role-guarded, own-school only
- [ ] Student (own records only) — NOT BUILT. `Membership.Role.STUDENT` exists but no student login or portal; deliberately deferred until after T18/T20/T21

## 3. Foundation (current phase)

- [x] Project structure, split settings, `.env` secrets, PostgreSQL, pytest config
- [x] Custom User (username login, optional email and phone) — built and verified; T7e added 2026-11-10: login and password reset accept username, email or phone; one-time codes (email free, SMS console until T18) for activation and password reset; OWNER VERIFIED 2026-11-10
- [x] Login attempt limiting and audit log (H2/H3)
- [x] School (tenant) model — DONE (verified) T3: `apps.schools.School`, 7 tests
- [x] Membership (user, school, role) — DONE (verified) T3: user + school + one role, unique per pair
- [x] Tenant-scoped queries/managers and tenant isolation tests — DONE: `SchoolOwnedModel` + `.for_school()`; every school-owned app ships isolation tests, including lookup-by-ID 404s
- [x] Academic Session and Academic Period (configurable, not hard-coded) — DONE (verified) T4/T5: per-school sessions and periods with one current period, 21 tests
- [x] Roles and permission checks on the backend — DONE: `@role_required` on views, `require_role` + `ensure_owned` in services, `get_for_school_or_404` for lookups; role matrix tests across every module

## 4. Modules (build in this order, one at a time)

1. [x] Classes, sections, levels (Primary/JSS/SS), subjects, teacher assignments — DONE (verified) T8: sections as own table, teacher assignments per session, owner-verified in browser 2026-10-26
2. [x] Students and parents (parent with many children; history kept across promotions; statuses: active, graduated, withdrawn, suspended, transferred) — DONE (verified) T9 + office parent accounts, owner-verified 2026-10-29
3. [x] Attendance (present, absent, late, excused; statistics; history) — DONE (unverified in browser) T10 2026-10-26; form-teacher-only marking
4. [x] Admissions (application, review, accept/reject, admission number, convert to student) — DONE (verified in browser) 2026-11-01: internal pipeline (public online form stays FUTURE; T21d built the public admissions info page only, no online form yet); auto APP-xxxx references per school; 5 states applied → reviewed → admitted/declined → converted; enrolment keeps the school's manual admission-number rule and builds the class history row; owner/admin only, tenant isolated, audited, 26 tests
5. [x] Assessments and results (configurable components and grade scales; calculated totals/grades/remarks; configurable ranking) — built and owner-verified 2026-10-29; ranking built 2026-10-30 behind `School.show_ranking` (per-school toggle, HTML restyle owner-approved 2026-10-30)
6. [x] Result workflow: Draft, Submitted, Reviewed, Approved, Published; no silent edits after publish; audit record for changes — DONE (verified) 2026-10-29, with workflow notifications
7. [x] Report cards (PDF) — DONE (verified) 2026-10-29 (WeasyPrint A4 terminal report); redesigned + matching HTML page 2026-10-30
8. [x] Finance: fee structure, invoice, invoice items, payments, payment allocation, receipt, balance (full and partial payment, manual recording) — DONE (verified by owner in browser 2026-11-16). Invoice print restyled (masthead + document-style print, commits `4e8c601`, `9c9e965`). Open: receipt page design — deferred to the final UI pass once the owner uploads the latest design
9. [x] Dashboards (admin, teacher, parent) using real data only — built 2026-11-04, owner VERIFIED in browser 2026-11-16 with live data (bursar dashboard checked via test bursar1 + audited payments): one /dashboard/ URL, role sections for owner/admin, bursar, teacher, parent; current-term scoped, tenant isolated, 10 tests; no charts (stat cards only). Accepted as-is; canvas matching for teacher/parent/bursar deferred to the final UI pass
10. [x] Announcements and in-app notifications — announcements DONE (verified in browser) 2026-11-03 (built 2026-11-02): audience notices (everyone/staff/teachers/parents), bell fan-out via notifications app, archive takedown; in-app notifications to individuals existed since the results workflow
 11. [x] Timetable — built 2026-11-03, verified in browser by owner 2026-11-04: per-class grids for the current session; slot = class (optional section override), subject or labelled break/assembly, day + start/end; overlaps refused (class-wide vs section rules); teachers derived from TeacherAssignment (section-exact preferred); archive/restore, never delete; copy to next session (service); managers build, teachers read only their classes + personal "My timetable" page; 36 tests
12. [x] Documents with controlled access — built 2026-11-04, owner-verified in browser (DONE, verified): owner/admin upload + archive, audiences managers/all staff/everyone, server-checked downloads (no direct media URLs), extension+size guards, tenant isolated, audited, 21 tests (local storage; Cloudinary/R2 planned for T18)
13. [ ] Analytics (student, academic, finance, attendance)
14. [x] Audit log — read-only page built 2026-11-04, owner-verified in browser (DONE, verified): owner/admin only, newest first, search + date range, paginated 25/page, tenant isolated; the recording itself existed since H3
15. [x] REST API (only where it adds value) — built 2026-11-12, owner VERIFIED 2026-11-16: read-only API v1 at `/api/v1/` (token login for future phone apps; me/children/child-results/announcements/timetable), role + tenant re-checked per endpoint, no writes, 37 tests, suite 604
16. [ ] Production deployment (Render), backups, HTTPS — BACKUPS built AND VERIFIED 2026-11-12: `db_backup` management command (dumpdata JSON + rotation, refuses under DEBUG unless forced) — real dump under `backups/`, GitHub Actions run green. T18 DEPLOYMENT CODE BUILT 2026-12-01 (commit `8adf5ce`, 633 passed, local prod smoke test green): Dockerfile + `render.yaml` for Render Free, Neon pooled `DATABASE_URL`, WhiteNoise static files, B2 media + nightly GitHub Actions backups with `--upload` rotation, Brevo HTTPS email, Termii SMS behind `SMS_BACKEND` with fail-fast credentials, `DEPLOY.md` runbook. NOT LIVE YET: first deploy, real HTTPS cert and the DEPLOY.md section 8 checklist are the owner's next steps. PILOT DATA SEEDED 2026-12-04: Five Star Model School copied from the local DB into Neon (1,993 rows, 33 tables, md5-identical, first backup taken). NIGHTLY BACKUP PROVEN AUTONOMOUS 2026-12-15: six consecutive scheduled runs (#8-#13) green with nobody clicking, B2 `backups/` rotated to exactly 7 objects, newest file downloaded and validated (1,997 objects, 35 models, 628 audit rows). STILL OPEN: the owner's browser walk, Brevo reset email and the document→B2 round-trip — currently blocked because the owner's PC and browser cannot reach `*.onrender.com` at the TLS layer (app verified healthy from outside; see PROJECT_STATE Known issues)
17. [x] School public home page (T21) — **T21 COMPLETE AND VERIFIED BY OWNER 2026-12-17.** **T21a DONE (verified by owner 2026-12-17)**, commit `5553a80`: public page `/schools/<slug>/` with real stats, programmes, admissions band and contact (empty sections hidden, no pupil data); owner/admin Website settings `/website/` with validated photos (≤1600 px, 2 MB, Pillow-checked, audited); subdomain middleware ready for `PUBLIC_BASE_DOMAIN` plus dev `<slug>.localhost`; 46 tests. **T21b DONE (verified by owner 2026-12-17)**, commit `85cf09f`: `GalleryPhoto` (migration `website.0001`), manager `/website/gallery/` (batch upload, caption + show/hide edit, parental-permission warning), public "Life at school" preview (6) + full gallery `/schools/<slug>/gallery/`, 39 tests. **T21c DONE (verified by owner 2026-12-17)**: `NewsPost` (migration `website.0002`), manager `/website/news/` (list, New post, Edit/hide), home "Latest news" preview (3 newest titles + dates), full public news page `/schools/<slug>/news/`, News nav link when posts are published, 38 tests. **Gallery display redesigned 2026-12-17:** uniform 4:3 tiles with caption overlay and hover zoom, touch-friendly photo viewer (previous/next, arrow keys, counter, backdrop/Esc close), `#photo-<pk>` deep links from home tiles, 4 tests, suite **827 passed**. **Gallery framing fix 2026-12-17:** every gallery upload is cropped edge to edge to a fixed 1200×900 4:3 frame (top-biased centre so faces stay in frame), EXIF orientation applied on upload, `remake_gallery_photos` command crops stored pictures not already 1200×900 (skipping finished ones, safe to rerun; seam guessing removed after it over-cropped pk6/pk12, both restored locally), local 12 pictures visually checked, 12 tests updated/added, suite **839 passed** with T21d at **852 passed**, commit `bf28e4d`, command cleanup commit `5a79d6c`. **T21d DONE (verified by owner 2026-12-17):** public admissions info page `/schools/<slug>/admissions/` (status from the current session, school-entered `School.admissions_text` edited in Website settings, classes offered, office contact card), migration `schools.0005`, Apply now / Apply for admission buttons point to it, 13 new tests, suite **852 passed**. Owner checked T21b/c/d in the browser: "all check well"

## 5. Technical rules

- TECH: Every school-owned record has a school link (direct or through a safe relationship); queries are school-scoped; URL/API lookups verify the school and the user's permission.
- TECH: Archive, do not delete, configuration that is in use (classes, fee items, grade scales).
- TECH: Results store a snapshot of the grade scale and weights used.
- TECH: Money uses `DecimalField`, database transactions, payment allocations, and idempotent payment references. Never overwrite financial history.
- TECH: Pagination, `select_related`/`prefetch_related`, and indexes for list pages.
- TECH: Tests for tenant isolation, permissions, parent-child access, result and fee calculations.
- TECH: Secrets only in environment variables. Separate development and production settings.
- TECH: No fake dashboard data in the finished product.
- TECH: Stack: Python, Django 5.2, DRF, PostgreSQL, Django Templates, Tailwind, Alpine.js, Chart.js, pytest. Add Paystack, WeasyPrint, Celery/Redis, Cloudinary, drf-spectacular only when needed.

## 6. Future ideas (not MVP)

- FUTURE: Online payments (Paystack), SMS/WhatsApp/email, online admissions, subscriptions and school billing, parent/student mobile apps, boarding, transport, hostel, library, payroll, e-learning, AI analytics, React frontend if justified.

## 7. Open questions to settle through configuration, not blocking

- Exact assessment components and weights at the pilot school
- Grade boundaries and whether ranking is used
- Fee items, class-based differences, discounts, instalments
- Required student fields