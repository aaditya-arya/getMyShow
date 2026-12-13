# getMyShow

A complete local event ticket booking application for the Incubyte TDD assessment.
The React interface connects to Django REST Framework and PostgreSQL: registration,
email login, discovery/search, ticket confirmation, My Bookings, cancellation and
staff event management. The interface is English-only, responsive and purple-themed.

The [37-point frontend verification tracker](docs/frontend-verification.md) and
[assessment/FAQ audit](docs/assessment-audit.md) link each requirement to evidence.
All 11 required API operations are connected. [GitHub Actions passed for the tested
source revision](https://github.com/aaditya-arya/getMyShow/actions/runs/49133078397).

![Event discovery](docs/screenshots/discovery.png)

## Stack and structure

- Python 3.13, Django 5.2, Django REST Framework and Simple JWT.
- Local PostgreSQL on localhost:5432; development database `event_booking`.
- React, TypeScript, Vite and Tailwind; no router/state-management dependency.
- pytest/pytest-django, Vitest/React Testing Library and optional Playwright verification.

```text
backend/accounts/       Registration, password validation and email/JWT login
backend/events/         Inventory model/migration, permissions, CRUD and search
backend/bookings/       Atomic booking/cancellation, migration and own history
backend/tests/          Contracts, rollback and PostgreSQL concurrency tests
backend/browser_tests/  Built frontend + real Django/PostgreSQL browser flow
frontend/src/pages/     Authentication, discovery, My Bookings and admin screens
frontend/src/api.ts     Typed API requests and error handling
frontend/src/hooks.ts   Collection loading and live event clock
scripts/verify.py       Complete verification and report generation
backend/config/production.py  Environment-only hosted PostgreSQL/HTTPS configuration
deployment/            Production environment template and Linux deployment instructions
.github/workflows/     PostgreSQL/Chromium/Gunicorn verification pipeline
reports/final/          Final report, JUnit, coverage and command output
docs/screenshots/       Actual browser screenshots from disposable test records
prompts/                Required official conversation exports (still pending)
```

`frontend/src/main.tsx` mounts **BookingApp.tsx**. The original `App.tsx` and its
five unchanged tests remain as a historical visual prototype; its placeholder
panels are not mounted by the application. Connected tests cover the production
component separately.

## Architecture

The browser renders React pages and sends JSON requests through the local Vite
proxy (or a configured HTTPS API origin when hosted). Django REST Framework
authenticates the JWT, enforces staff/ownership permissions, validates input and
uses Django's ORM against PostgreSQL. React displays loading, empty and error
states from those requests; it does not maintain a substitute event inventory.

Each Booking belongs to one User and one Event. Protected foreign keys retain
history, and the saved decimal total records the original booking price. Event
row locks coordinate booking, cancellation and admin inventory writes. Database
migrations and constraints manage the schema and basic integrity rules.

## Local setup (PowerShell)

Install Python 3.13, Node.js 24.11+ (24.x) and PostgreSQL. No Docker is used.
From a fresh clone:

```powershell
git clone https://github.com/aaditya-arya/getMyShow.git
cd getMyShow
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
Copy-Item .env.example .env
git config core.hooksPath .githooks
git config commit.cleanup verbatim
```

Edit `.env` with your PostgreSQL password and a private Django secret key. Keep
it out of Git. For an existing checkout, retain your existing `.env`.
The example names every setting. If the empty development database does not
exist, create it once with `createdb -U postgres event_booking`.
Django migrations manage all application tables; no manual SQL is required.

Start Django from the repository root:

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py runserver
```

In another terminal from the repository root:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Open the URL printed by Vite, usually **http://localhost:5173**. The `/api` proxy
connects to Django at **http://127.0.0.1:8000**. The backend root has no homepage;
React is the user interface. Keep both processes running.

To try the production frontend locally, keep Django running and use:

```powershell
cd frontend
npm.cmd run build
npm.cmd run preview
```

Preview uses the same API proxy. `GETMYSHOW_API_TARGET` can override that target
for local verification. No production deployment is configured.

For deployment preparation, see [the production guide](deployment/README.md).
Local defaults still use the existing `.env`, `event_booking` and Vite proxy.
Production settings, private host variables and `VITE_API_BASE_URL` support a
separate HTTPS API/frontend without overwriting the local configuration.

### Administrator setup and usage

There are no bundled accounts, default passwords or automatically seeded events.
From `backend`, run:

```powershell
..\.venv\Scripts\python.exe manage.py createsuperuser
```

Choose an internal username, a **unique email** and strong password. Sign in on
the website with that email/password, then select **Manage events**. Django's
staff flag grants admin permissions; admins do not have to be superusers.
Website registration always creates customers and cannot grant staff privileges.

Create an event as admin. Register a separate customer through **Register now**,
sign in, find the event, choose tickets and confirm. **My bookings** shows the
saved original total and allows cancellation before the start time. Admin
inventory includes past records; customer discovery shows upcoming events only.

## API contract

URLs omit trailing slashes. Registration/login are public. Other routes require
`Authorization: Bearer <access>`.

| Method | Endpoint | Access / behaviour |
| --- | --- | --- |
| POST | `/api/auth/register` | Public: full_name, email, password, confirm_password |
| POST | `/api/auth/login` | Public: email/password; returns access JWT and user/role |
| GET | `/api/events` | Authenticated: upcoming events ordered by start time, ID |
| GET | `/api/events/search` | Authenticated: combined search/range filters |
| GET | `/api/events/manage` | Staff: all inventory, including past events |
| POST | `/api/events` | Staff: create |
| PUT | `/api/events/<id>` | Staff: update event details |
| DELETE | `/api/events/<id>` | Staff: delete if no booking history exists |
| POST | `/api/events/<id>/add-seats` | Staff: `{ "seats": 50 }` |
| POST | `/api/events/<id>/book` | Authenticated: `{ "tickets": 2 }` |
| GET | `/api/bookings/me` | Only the caller's bookings |
| POST | `/api/bookings/<id>/cancel` | Owner only, before the event, once |

Event fields: generated `id`, unique case-sensitive `event_code`, `name`, `venue`,
free-text `category`, ISO `date_time`, decimal `ticket_price`, integer `available_seats`.

```json
{
  "event_code": "GMS001",
  "name": "Ahmedabad Music Festival",
  "venue": "Ahmedabad",
  "category": "Concert",
  "date_time": "2026-12-25T19:00:00+05:30",
  "ticket_price": "999.00",
  "available_seats": 100
}
```

Choose a future date when trying the example after December 2026. Prices/seats
must be nonnegative; free/sold-out events are valid. Added seats/tickets must be
positive JSON integers, rejecting fractions, booleans and strings. Rejected
requests preserve inventory. Prices support two decimal places up to 99,999,999.99;
seats support 0 through 2,147,483,647, with overflow checks on addition/restoration.

Search combines filters with AND: `name`/`venue` use case-insensitive contains,
`category` uses exact case-insensitive matching, `date_from`/`date_to` are inclusive
ISO calendar dates in Asia/Kolkata, and `min_price`/`max_price` are inclusive
decimal bounds. Invalid values and reversed ranges return validation errors.

```text
GET /api/events/search?name=music&venue=ahmedabad&category=concert&date_from=2026-12-25&date_to=2026-12-25&min_price=500&max_price=1000
```

Create returns 201; update/additions/cancellation 200; deletion 204. Validation
returns 400; authentication 401; non-admin writes 403; missing/another user's
booking 404. Deleting an event with any booking history returns 409.

### Integrity and authentication decisions

- Booking uses `transaction.atomic()` and `select_for_update()` on the event.
  It checks current time/stock, deducts seats and inserts the booking together.
  Simultaneous requests serialize on that event row.
- Total price is a decimal snapshot of price Ã— quantity at booking time. The
  server supplies user, status and amount; callers cannot override them.
- Cancellation locks the event first, then the owned booking, rechecks time/status,
  restores seats and changes status atomically. Duplicate concurrent cancels
  restore seats once. Original quantity, total and timestamp remain saved.
- Admin update/delete/add-seats use the same event lock. Protected foreign keys
  retain booking history, including cancelled records.
- Database constraints enforce unique codes, nonnegative prices/seats, positive
  booking quantities and valid totals/status.
- Django validates/hashes passwords; login matches email case-insensitively.
  API registration validates unique email. The built-in user model is unchanged;
  use unique emails when manually provisioning administrators too.
- JWT authentication/permissions are enforced on the backend. Access tokens use
  Simple JWT's five-minute default. The frontend stores the session per tab in
  sessionStorage and clears it on expiry/401. Sign out clears the local session;
  refresh tokens/server-side token revocation are not implemented.

## Tests and actual final report

Backend contracts from the repository root:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -v
```

pytest creates, migrates and drops **test_event_booking**. PostgreSQL must run,
and the role needs test-database creation permission. Tests never use
`event_booking`. Run one pytest process at a time because the test DB name is fixed.

Frontend checks from `frontend`:

```powershell
npm.cmd test
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run build
```

Complete browser verification/report, from the root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-browser.txt
.\.venv\Scripts\python.exe scripts/verify.py
```

Windows browser tests use installed Microsoft Edge headlessly. Alternatively:

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
$env:GETMYSHOW_BROWSER_CHANNEL = "chromium"
.\.venv\Scripts\python.exe scripts/verify.py
```

The script checks Django/migrations and production security settings, explicitly
type-checks/builds/lints React, runs component coverage
and all backend/browser tests, then derives the report from JUnit and exit codes.
The browser fixture starts Vite preview and Django's live test server, creates
only disposable test records and captures screenshots. Playwright is optional
development tooling, not a runtime dependency.

Read the [final automated report](reports/final/test-report.md) for actual counts,
coverage, command logs and tested revision. Concurrency tests use independent
PostgreSQL connections; failure-injection cases verify rollback. These are
focused correctness checks, not a production load/cross-browser audit.

The CI pipeline runs those same checks on Ubuntu with PostgreSQL and Chromium,
and installs Gunicorn to exercise the production WSGI entry point. The successful
[tested-source run](https://github.com/aaditya-arya/getMyShow/actions/runs/49133078397)
includes actual result artifacts. Later documentation/report commits may start a
new run; check [Actions](https://github.com/aaditya-arya/getMyShow/actions) for its
current status. No cloud credentials are needed for CI.

## Screenshots

Actual built frontend talking to Django/PostgreSQL, using disposable test records;
these are not mockups or seeded development data.

| Screen | Capture |
| --- | --- |
| Landing | [Desktop landing](docs/screenshots/landing.png) |
| Registration | [Registration page](docs/screenshots/registration.png) |
| Discovery | [Search and cards](docs/screenshots/discovery.png) |
| Booking | [Quantity and confirmation](docs/screenshots/booking-confirmation.png) |
| My Bookings | [Confirmed tickets](docs/screenshots/my-bookings.png) |
| Cancellation | [Cancelled record](docs/screenshots/cancellation.png) |
| Admin | [Event management](docs/screenshots/admin.png) |
| Mobile | [390px discovery](docs/screenshots/mobile.png) |

## TDD and Git history

Separate real Red/Green stages are preserved for registration, login, events,
booking, cancellation, staff inventory and frontend flows. Booking Red is
`d52af57`, Green `191d136`; cancellation Red `2bccad9`, Green `49fa76e`.
The cancellation setup correction is separately recorded in `3c1e4f5`: a stale
event save was restricted to the date field without weakening assertions.
The clock-boundary regression was reproduced in `320c6fd` before the hook fix.

Pre-session tests, including the user's unrelated local registration-test edit,
are preserved. The local edit is not included in commits. There are no invented
refactor commits or squashed Red stages. The frontend hook refactor followed
passing workflows and retained them.

Every AI-assisted commit describes the assistance and uses two empty lines before:

```text
Co-authored-by: Codex <codex@users.noreply.github.com>
```

The hook checks spacing. Use a message file and
`git -c commit.cleanup=verbatim commit -F <message-file>`. Keep frequent pushes.

## My AI Usage

**Tool used:** Codex by OpenAI.

I used Codex to read the assessment/FAQ, configure the selected stack and local
PostgreSQL, write tests before feature implementation and preserve Red/Green
commits. Codex implemented APIs, validators, JWT permissions, models/migrations,
transaction locking, the connected React interface and verification tooling.
It ran actual checks, created two stage illustrations and captured real app screenshots.
No additional frontend runtime library was introduced for routing/state management.

For the submission review, Codex checked both original PDFs, retained the working
booking modules and purple design, and added targeted browser verification for the
remaining checklist behaviours. It wrote failing production/CORS/API-origin tests,
then implemented isolated production settings and exact CORS origins with the
established django-cors-headers/dj-database-url libraries. Gunicorn is the separate
Linux production-server dependency. Codex also added GitHub Actions, verified the
remote run succeeded, and refreshed the actual local report/screenshots. No real
hosted database, secret or deployment URL was invented or provisioned.

Booking and cancellation were separate TDD cycles. The first cancellation run
exposed an error in the new test arrangement; Codex corrected only that setup in
its own commit. TypeScript found unsupported options in new role-name queries;
removing them retained exact matching and assertions. The browser harness was
corrected to check ORM state on a separate connection rather than disabling
Django's async-safety guard. These are disclosed test/tooling fixes, not hidden
changes to the original tests or fabricated results.

AI accelerated implementation and helped identify transaction edge cases. Evidence
comes from failing/passing commits, actual outputs and browser flows; it does not
replace understanding the code or imply a human review that has not occurred.

**Required AI history remains pending.** `prompts/README.md` is guidance, not an
export. The assessment requires every actual unedited session or public share
link. Use the tool's official export/share control after this turn. Do not publish
internal runtime logs, summaries or reconstructed transcripts. Only permitted
credential/personal-information/local-path redactions may be made and must be
disclosed. This remains a submission blocker until supplied.

## Remaining scope and limits

The required local application is implemented. CI passed on Linux/Chromium; local
browser checks use Edge. Production settings/CORS/Gunicorn startup are prepared
and checked, but a hosted deployment, managed database connection, DNS/certificates,
production load and wider cross-browser auditing were not attempted. No payment gateway, seat map, email
verification/password recovery or token refresh is included. Complete official
AI conversation exports are still pending. The actual report records any failed
or unavailable automated checks; this README is not a substitute for test evidence.


## Generated artwork

Both photographs were generated with the built-in OpenAI image generation tool and copied into the project. No third-party event photographs are used. The following are the actual generation prompts, not conversation-history exports.

- Concert: `frontend/public/images/stage-concert.png`
- Conference: `frontend/public/images/stage-conference.png`

<details>
<summary>Generation prompts</summary>

**Concert**

Use case: photorealistic-natural. Asset type: landscape editorial photograph for an event ticket booking website, not a website screenshot. A charismatic young Indian female singer performing on stage with a live band at a large indoor concert, handheld microphone naturally held, vivid violet and magenta stage beams, warm amber rim light, atmospheric haze, excited audience silhouettes and raised hands across the lower foreground, candid high-end concert photography, rich natural texture, balanced stage and crowd composition, wide landscape 3:2 framing. No typography, no logos, no watermark, no collage or borders. This will be cropped into a large website photo and event card.

**Conference**

Use case: photorealistic-natural. Asset type: landscape editorial photograph for an event ticket booking website, not a website screenshot. An inspiring Indian speaker on a theatre stage addressing a seated audience at a creative conference, audience backs visible in the foreground, speaker framed clearly near the center on a softly lit stage, warm amber lighting with subtle purple accents, candid documentary photography with realistic faces and fabrics, welcoming thoughtful energy, wide landscape 3:2 framing. No typography, no lettering on screens, no logos, no watermark, no collage or borders. This will be cropped inside a decorative star-shaped website image and a wide crowd banner.

</details>
