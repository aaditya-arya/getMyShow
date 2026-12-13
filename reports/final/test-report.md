# getMyShow final automated verification

Generated: 2026-12-13T16:01:25.757380+00:00
Tested source commit: `8134868c9abc291265f2dc6deaae16d955532bba`. Report artifacts are committed afterwards.

| Check | Exit code | Result |
| --- | --- | --- |
| [django-check](django-check.txt) | 0 | PASS |
| [migration-consistency](migration-consistency.txt) | 0 | PASS |
| [applied-migrations](applied-migrations.txt) | 0 | PASS |
| [frontend-build](frontend-build.txt) | 0 | PASS |
| [frontend-lint](frontend-lint.txt) | 0 | PASS |
| [frontend-tests](frontend-tests.txt) | 0 | PASS |
| [backend-and-browser-tests](backend-and-browser-tests.txt) | 0 | PASS |

| Suite | Tests | Failures | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Backend + real browser | 147 | 0 | 0 | 0 |
| Frontend Vitest | 14 | 0 | 0 | 0 |

Backend application line coverage: **99.61%** ([coverage XML](backend-coverage.xml)).

Machine-readable results: [backend/browser JUnit](backend-junit.xml), [frontend JUnit](frontend-junit.xml), [run metadata](results.json).

Backend/browser tests use PostgreSQL `test_event_booking`, never the development database. The browser test runs the production Vite build against Django's live test server with real JWTs and APIs. It exercises admin create/edit/add seats/delete, registration/login, search, sold-out states, booking, cancellation, protected deletion and expired sessions; it asserts mobile layout width and no uncaught browser JavaScript errors.

Concurrency tests use independent PostgreSQL connections for simultaneous bookings and duplicate cancellations. Failure-injection tests check atomic rollback. These are bounded integration cases, not a production load test.

[Application screenshots](../../docs/screenshots/) are captured by the browser test from real disposable test records. Frontend Vitest coverage measures component tests; browser coverage is not included in those frontend coverage numbers.

Reproduce from the repository root: `python scripts/verify.py` after installing normal dependencies and `backend/requirements-browser.txt`. Windows uses installed Microsoft Edge by default; see README for Chromium instructions.

Deployment and complete official AI conversation exports are outside this automated run and remain separate submission checks.
