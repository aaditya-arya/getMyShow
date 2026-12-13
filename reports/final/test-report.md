# getMyShow final automated verification

Generated: 2026-12-13T16:26:55.747917+00:00
Tested source commit: `00d073286008d971b0afc98bd78e637fb8e984a2`. Report artifacts are committed afterwards.

| Check | Exit code | Result |
| --- | --- | --- |
| [django-check](django-check.txt) | 0 | PASS |
| [migration-consistency](migration-consistency.txt) | 0 | PASS |
| [applied-migrations](applied-migrations.txt) | 0 | PASS |
| [production-settings](production-settings.txt) | 0 | PASS |
| [frontend-typecheck](frontend-typecheck.txt) | 0 | PASS |
| [frontend-build](frontend-build.txt) | 0 | PASS |
| [frontend-lint](frontend-lint.txt) | 0 | PASS |
| [frontend-tests](frontend-tests.txt) | 0 | PASS |
| [backend-and-browser-tests](backend-and-browser-tests.txt) | 0 | PASS |

| Suite | Tests | Failures | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Backend + real browser | 163 | 0 | 0 | 0 |
| Frontend Vitest | 16 | 0 | 0 | 0 |

Backend application line coverage: **99.61%** ([coverage XML](backend-coverage.xml)).

Machine-readable results: [backend/browser JUnit](backend-junit.xml), [frontend JUnit](frontend-junit.xml), [run metadata](results.json).

Backend/browser tests use PostgreSQL `test_event_booking`, never the development database. The browser test runs the production Vite build against Django's live test server with real JWTs and APIs. It exercises admin create/edit/add seats/delete, registration/login, search, sold-out states, booking, cancellation, protected deletion and expired sessions; it asserts mobile layout width and no uncaught browser JavaScript errors.

Concurrency tests use independent PostgreSQL connections for simultaneous bookings and duplicate cancellations. Failure-injection tests check atomic rollback. These are bounded integration cases, not a production load test.

[Application screenshots](../../docs/screenshots/) are captured by the browser test from real disposable test records. Frontend Vitest coverage measures component tests; browser coverage is not included in those frontend coverage numbers.

Reproduce from the repository root: `python scripts/verify.py` after installing normal dependencies and `backend/requirements-browser.txt`. Windows uses installed Microsoft Edge by default; see README for Chromium instructions.

Deployment and complete official AI conversation exports are outside this automated run and remain separate submission checks.

## Submission audit and CI

Frontend component-test line coverage: **81.72%**.

All 37 requested frontend behaviours are mapped to evidence in [the tracker](../../docs/frontend-verification.md); [the assessment/FAQ audit](../../docs/assessment-audit.md) identifies the outstanding original-history export.

The [Linux CI run for the application source](https://github.com/aaditya-arya/getMyShow/actions/runs/49133078397) completed successfully, including PostgreSQL/Chromium verification and the production WSGI check. [Actual observed CI metadata](ci-status.json) records its SHA and step conclusions. Later report/documentation commits may trigger a new run; this claim applies to the linked run.

Production settings/CORS and deployment instructions are prepared, but no real hosted database connection, hosted deployment, DNS or TLS certificate has been provisioned or verified. The local production check explicitly reports that native Windows does not execute Gunicorn; Linux CI covers that server.

The preserved unrelated local registration-test comment was present during local verification and is intentionally excluded from commits. Application code was not changed after the verified source revision.
