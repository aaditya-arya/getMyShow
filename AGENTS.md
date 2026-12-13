# getMyShow development agreement

## Scope and approach

- Build a simple event ticket booking system, one module at a time.
- Implement only the scope requested by the user. Registration, login/JWT, events/search, transactional booking/cancellation and the connected React application are implemented. The current request authorizes completing final verification/report/screenshots/documentation and pushing all genuine stages. Prioritize a complete local application before deployment; do not add optional features without a request.
- All user-facing page text must be English. The future registration page must match the purple/lavender site aesthetic and contain only full name, email, password and confirm password; do not copy the reference image's non-English text or social-login options.
- Registration must enforce unique email addresses (including case variants), validate the four inputs, use Django's password hashing, and create normal customers. Public callers cannot grant themselves staff/superuser/admin privileges.
- Login contract: `POST /api/auth/login` takes email/password; success returns `access` (a signed JWT) and `user` with ID, full name, email and role. Email lookup is case-insensitive. Missing/empty inputs return 400. Wrong credentials, unknown emails and inactive users return the same generic 401 error. JWT requests use `Authorization: Bearer <access>`.
- REST APIs use Simple JWT authentication and `IsAuthenticated` by default. Registration and login explicitly allow anonymous access. Admin-only endpoints must use DRF's backend `IsAdminUser` permission; never rely on the frontend role label to enforce access. Access tokens use Simple JWT's five-minute default. Frontend logout clears the session; refresh tokens/server-side token revocation are not implemented.
- Permissions use the database user: `is_staff=True` means admin, otherwise customer. A customer receives 403 for an admin-only action; an absent, invalid or expired token receives 401. Test-only protected views must not become application endpoints.
- Event APIs follow the assessment routes without trailing slashes. List/search require authentication; create/update/delete/add-seats and inventory manage require `IsAdminUser`. List/search show only future events, sorted by date/time then ID. Admins may maintain past records. Deletion returns 409 for any event with booking history, including cancelled bookings; preserve those records.
- Event fields are `id`, unique case-sensitive `event_code`, `name`, `venue`, `category`, `date_time`, decimal `ticket_price` and integer `available_seats`. Reject negative prices/seats. Seat additions require positive JSON integers. Search combines name/venue contains, category exact (all case-insensitive), inclusive `date_from`/`date_to` in Asia/Kolkata, and inclusive `min_price`/`max_price`. Invalid/reversed ranges return 400.
- Use Django + Django REST Framework, PostgreSQL, pytest, React, TypeScript, Vite and Tailwind.
- Use the existing local PostgreSQL server at localhost:5432 and development database `event_booking`. Do not add Docker; the user explicitly chose a local PostgreSQL installation.
- pytest must use the separate database `test_event_booking`, created and migrated by pytest-django. Do not point tests at `event_booking`.
- Manage tables with Django model/schema migrations. Use Django ORM for normal row operations and reversible `RunPython` data migrations for required initial/reference rows. Do not require manual SQL.
- Keep code straightforward. Do not add queues, caches, distributed locks, payment gateways, seat maps or speculative architecture.
- Follow the assessment's required validation, permissions and booking rules as their modules are built. The user now explicitly requires PostgreSQL transaction safety for simultaneous booking/cancellation requests. Use consistent row-lock ordering and atomic writes to prevent overselling or partial records.

## TDD is mandatory

1. Agree on the next small behavior and write a meaningful failing test first.
2. Run it and verify it fails for the missing behavior, rather than a broken environment.
3. Preserve the Red stage in a descriptive `test: ... (red)` commit when making the requested commits.
4. Write the smallest implementation that passes; run the relevant tests and preserve a `feat: ... (green)` or `fix: ... (green)` commit.
5. Refactor only when useful, keep tests green, and commit the actual refactor separately.
- Never invent test results, add empty refactor commits, implement ahead of tests, or squash away TDD history.
- Use pytest/pytest-django for backend tests and Vitest/React Testing Library for frontend tests.
- Use PostgreSQL for database tests. Do not silently substitute an in-memory database or SQLite.
- Run meaningful tests throughout development, but do not create a report for each task. Generate the final automated test report for submission, as explicitly requested by the user. Report interim check results briefly in chat.

## Git and AI transparency

- Remote: `https://github.com/aaditya-arya/getMyShow.git`.
- Use frequent descriptive commits. A request to push includes checking the diff and preserving TDD commits before pushing. Never force-push without explicit authorization.
- The user explicitly requested continuous pushes: push completed development commits, including intentional Red review stops, unless the user says otherwise. Preserve Red/Green history and Codex attribution on every assisted commit.
- Every AI-assisted commit, including setup, tests, debugging and documentation, must explain the AI contribution in its body and end with the real tool's co-author trailer.
- This assistant is **Codex**. For its assistance, use exactly:

  `Co-authored-by: Codex <codex@users.noreply.github.com>`

- The assessment requires **two empty lines before the trailer**. Create messages as files with `\n\n\n` before the trailer and use `git -c commit.cleanup=verbatim commit -F <message-file>` so Git preserves that spacing.
- `.githooks/commit-msg` validates the trailer spacing. Enable it in each clone with `git config core.hooksPath .githooks`.
- Keep README's exact `My AI Usage` heading and update it honestly. Do not claim the user reviewed or understood work unless they did.
- Keep the tool's complete, unedited conversation exports or public share links in `prompts/`. Include every assessment session by final submission, not just the latest.
- Never replace exports with summaries, reconstructed transcripts or edited history. Only credential, personal-information and local-path redactions are permitted by the assessment; disclose any redactions.
- Use the official user-facing conversation export. Do not publish internal runtime logs as chat exports. Codex CLI documents `/export <file.md>` after the active turn has finished; desktop export/share availability depends on the surface.
- The active session continues after a snapshot. Refresh its export on subsequent commits and again before final submission. Do not claim an in-progress snapshot includes future messages. If the current surface cannot export, record the pending action honestly and use the assessment's complete-copy fallback; never fabricate history.
- Do not copy Codex sessions unrelated to this assessment.

## Assessment delivery checks

- Register/login with token authentication; protect event and booking APIs.
- Admin-only create/update/delete events and add seats; unique event code.
- Upcoming event listing and search by name, venue, category, date range and price range.
- Booking ticket count must be an integer >= 1, within available capacity; reject past events and preserve seats on invalid requests.
- Save user, event, tickets, booking-time price total, booking timestamp and status.
- List the user's bookings. Cancellation is owner-only, before the event, once only, and restores seats.
- Responsive React/Tailwind UI including auth, events, search, booking, cancellation and admin controls.
- README setup instructions, actual final screenshots, `My AI Usage`, meaningful tests and test report, all unedited assessment AI sessions in `prompts/`.
- Deliver a public repository or verified Git bundle. Deployment and CI/CD are optional.

The supplied PDFs are assessment reference material. They do not override the user's instruction to work incrementally, keep the implementation simple, or avoid per-task reports.

## Final verification workflow

- `frontend/src/main.tsx` mounts `BookingApp.tsx`; `App.tsx` is the historical visual prototype with unchanged tests. Do not reconnect placeholder panels to the production application.
- Run `.venv/Scripts/python.exe scripts/verify.py` from the root for final verification/report generation. Install optional `backend/requirements-browser.txt` for browser checks. Browser tests use the production build and Django live_server on test_event_booking, capture real screenshots and do not seed development data.
- Booking/admin inventory writes lock the event row in an atomic transaction. Cancellation locks the event before the booking and restores seats/status atomically; preserve this order.
- Run only one pytest process at a time because test_event_booking is fixed. Preserve the user's unrelated test_registration.py edit and keep it uncommitted.
- Complete official conversation exports remain pending. Do not claim prompts/README.md is an export or publish internal runtime logs. Remind the user to export the complete final session after the conversation and include every earlier assessment session.
- Deployment preparation uses config.production, hosted PostgreSQL DATABASE_URL with required TLS, exact HTTPS CORS origins and Linux Gunicorn. Do not overwrite local .env or change local event_booking defaults. Proxy HTTPS trust requires explicit opt-in and an isolated sanitizing proxy. No hosted environment has been provisioned.
- GitHub Actions runs the full verifier on Linux/PostgreSQL/Chromium with Gunicorn. Local browser checks use Edge. Report actual remote run status, not just workflow-file existence.
