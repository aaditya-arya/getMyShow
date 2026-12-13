# getMyShow

A simple event ticket booking system for the Incubyte TDD assessment, built one module at a time.

**Current stage: event management/search (Green).** All 114 backend tests pass: 76 event cases, 17 registration cases, 20 login/JWT cases and database isolation. Admins can create, update and delete events and add seats; authenticated users can list/search upcoming events. Frontend forms, booking and cancellation are not implemented. The entry page buttons still show availability panels.

## Stack

- Backend: Python 3.13, Django 5.2 LTS, Django REST Framework.
- Database: PostgreSQL; Psycopg connects Django to it.
- Backend testing: pytest, pytest-django and pytest-cov.
- Frontend: React, TypeScript, Vite and Tailwind CSS.
- Frontend testing: Vitest, React Testing Library, jest-dom, user-event and jsdom; V8 coverage.
- Authentication: Simple JWT access tokens with Django password authentication and DRF backend permissions.

Python dependencies are pinned in `backend/requirements.txt`; `backend/requirements.in` lists direct dependencies. Frontend versions are locked in `frontend/package-lock.json`.

## Structure

```text
backend/
  accounts/         Registration/login serializers and public API views
  events/           Event model, migration, serializers, permissions and search API
  config/           Django configuration, authentication defaults and API routes
  tests/            Registration, login, token and database isolation tests
frontend/
  src/              Entry page, event hero, navigation and interaction tests
  public/images/    Two original AI-generated stage photographs
prompts/            Location for unedited AI conversation exports
scripts/            Commit-format validation
AGENTS.md           Persistent module-by-module TDD and assessment rules
```

## Local setup (PowerShell)

Prerequisites: Python 3.13, Node.js 24.11+ within the 24.x series, Git, and a local PostgreSQL installation. PostgreSQL runs on `localhost:5432`; the development database is `event_booking`. Commands below start at the repository root.

```powershell
git clone https://github.com/aaditya-arya/getMyShow.git
cd getMyShow
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
git config core.hooksPath .githooks
git config commit.template .gitmessage
git config commit.cleanup verbatim
```

Skip `Copy-Item` if your `.env` already exists. Put your existing PostgreSQL username and password in `.env`; `.env.example` contains placeholders only. Use `POSTGRES_DB=event_booking`, `POSTGRES_HOST=localhost` and `POSTGRES_PORT=5432`. The database already exists on the development machine.

Django's test database user needs permission to create test databases. pytest-django creates and migrates the separate `test_event_booking` database, isolates each test's changes, and drops the test database after a normal test run. Do not create test tables manually or change the development database to the test database. Both environments use PostgreSQL.

Start the backend:

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py check
..\.venv\Scripts\python.exe manage.py runserver
```

The backend listens on `http://127.0.0.1:8000`. Its public authentication endpoints are `POST /api/auth/register` and `POST /api/auth/login`. The root URL returns a 404 because there is no backend homepage. Django migrations initialize the framework/user tables and the new event table. Registration and login reuse the built-in user model.

In a second terminal, from the repository root:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Open the local address Vite prints, normally `http://localhost:5173`. Vite forwards `/api` requests to Django; feature code should use relative API URLs. This avoids a separate CORS setup for local development. A production hosting arrangement can be decided later.

## Database changes without manual SQL

For new feature models or changes to existing models, run from `backend/`:

```powershell
..\.venv\Scripts\python.exe manage.py makemigrations
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py showmigrations
```

Commit generated migration files alongside the model changes. There are no custom feature models yet, so `makemigrations` currently reports `No changes detected`. Django's existing migrations create the framework tables in `event_booking`.

Use the Django ORM for ordinary row creation, updates and deletion. Required initial/reference rows can be introduced through reversible `RunPython` data migrations when a module needs them. Migrations do not require manually written SQL. See [Django's migration documentation](https://docs.djangoproject.com/en/5.2/topics/migrations/).

## Testing and reports

TDD is the main development method. Each small behavior follows **Red -> Green -> Refactor**:

1. Write a meaningful test and run it to see the intended failure.
2. Commit the Red stage with a descriptive `test: ... (red)` message.
3. Implement only enough behavior to pass, run the tests and commit `feat: ... (green)`.
4. Refactor when useful, rerun tests and commit the actual refactor separately.

Preserve these commits; do not squash away the TDD history. A setup commit is infrastructure, not a feature TDD cycle. The first feature tests will be written before their implementation. Tests should cover successful behavior, validation failures, permissions and database changes required by each module.

Backend commands, from `backend/`:

```powershell
..\.venv\Scripts\python.exe -m pytest
..\.venv\Scripts\python.exe -m pytest --cov=. --cov-report=term-missing --cov-report=html:../reports/generated/backend-coverage --junitxml=../reports/generated/backend.xml
```

Frontend commands, from `frontend/`:

```powershell
npm.cmd test
npm.cmd run test:watch
npm.cmd run test:coverage
npm.cmd run lint
npm.cmd run build
```

The PostgreSQL integration check verifies the active test database is `test_event_booking` and an ORM write succeeds against migrated tables there. All 76 event, 17 registration and 20 login/JWT cases pass unchanged, with their original Red commits preserved in history. Five frontend interaction tests cover registration/sign-in panels, all nine assessment navigation actions, the ticket badge, and dialog cancellation; frontend code is unchanged by the backend login step.

Run meaningful tests during development and share interim results in chat. Do not create a separate report for each task. Generate the final automated test report and application screenshots for submission once the required modules are complete. Generated test reports and coverage output are ignored by Git until the final submission artifact is deliberately added. CI/CD and deployment are optional follow-up work.

## Registration API and tests

`backend/tests/test_registration.py` sends unauthenticated JSON requests to `POST /api/auth/register`. The request has four fields: `full_name`, `email`, `password` and `confirm_password`. No username or account-role field is required from the visitor.

| Test group | Cases | What it checks |
| --- | --- | --- |
| Successful registration | 1 | Valid details create exactly one active customer, preserve their full name/email and return their ID. The customer is neither staff nor a superuser. |
| Duplicate email | 2 | A second registration using the same email, including different letter case, gets an email error and does not create or overwrite an account. |
| Missing fields | 4 | Leaving out any one of the four required fields returns an error for that field and creates no user. |
| Invalid details | 8 | Rejects an empty/whitespace-only name, empty/malformed email, empty password/confirmation, a four-character password and mismatched passwords. Each rejection creates no user. |
| Secure password storage | 1 | The stored value differs from the submitted password, Django can verify the correct password and reject an incorrect one, and the response exposes neither passwords nor their hash. |
| No admin self-assignment | 1 | Even if someone adds staff/superuser/admin fields to the request, public registration ignores them and creates only a normal customer. |

The invalid-password case follows the existing Django minimum of eight characters. Tests use Django's password verification rather than requiring a hard-coded hashing algorithm; see [Django's password documentation](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/).

From the repository root in PowerShell:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest tests/test_registration.py -v --tb=short
```

PostgreSQL must be running, but the Django web server does not need to be running. pytest-django creates/migrates the separate `test_event_booking` database and removes it afterward.

**Expected current result: 17 passed.** The preserved Red commit returned `404 Not Found` before the endpoint existed. The Green implementation now returns `201 Created` for successful registration and `400 Bad Request` with field errors for invalid input. The database, password and customer-privilege assertions now run and pass too. The tests were not changed to make them pass.

`accounts/serializers.py` uses REST Framework's required text/email fields and case-insensitive `UniqueValidator` for email, stores emails in lowercase, checks password confirmation, and calls Django's configured `validate_password()` validators. `create_user()` performs Django's built-in password hashing. Passwords and confirmation are write-only fields, so responses include only `id`, `full_name` and `email`.

To keep this step small, registration reuses Django's existing user table. The full name is kept together in its `first_name` field (maximum 150 characters). Django's required internal username is generated as a UUID string; the visitor does not choose or submit one. Staff and superuser flags are explicitly false, and privilege fields supplied by callers are ignored. No custom schema or migration is needed. Email uniqueness is validated by the registration API using a case-insensitive lookup.

`RegisterView` exposes a public JSON-only create endpoint, registered in `config/urls.py`. Registration itself does not log the user in or issue tokens; login is a separate request.

## Login and JWT authentication

The endpoint is `POST /api/auth/login` with `email` and `password`. Email lookup is case-insensitive. Successful login returns `200 OK` with an `access` JWT and a `user` object containing `id`, `full_name`, `email` and `role`. Passwords and password hashes are not returned. Requests to protected APIs use `Authorization: Bearer <access>`.

| Situation | Expected outcome |
| --- | --- |
| Correct email/password after registration | 200; receive a valid, signed, unexpired JWT for that user |
| Email with different letter case | Login succeeds for the same account |
| Incorrect password | 401; no token |
| Unregistered email | 401; no token |
| Missing or empty credentials | 400; errors identify the missing/empty fields (seven cases) |
| Inactive account | 401; no token |
| Customer logs in | Response role is `customer`; token permits normal protected access but not admin-only access |
| Administrator logs in | Response role is `admin`; token permits admin-only access |
| No token on a protected API | 401 |
| Valid token on a protected API | 200; request identifies the correct database user |
| Invalid token | 401, covering malformed text and a tampered signature |
| Expired token | 401, using a signed token with a past expiry; no sleeping or clock manipulation |

Incorrect passwords, unknown emails and inactive accounts all use the same generic error: `Invalid email or password.` Roles and permissions come from Django's database staff flag (`is_staff`), not a role submitted by the caller. Admins do not need to be superusers.

`LoginSerializer` finds the account by email, then calls Django's `authenticate()` with its internal username so Django verifies the stored password hash and active status. Unknown or ambiguous email matches fail with the same generic error. Active users receive a Simple JWT `AccessToken`. `LoginView` uses Simple JWT's `TokenViewBase`, and `config/urls.py` registers the login URL. The registration implementation is unchanged.

`config/settings.py` enables Simple JWT's database-backed `JWTAuthentication`, `IsAuthenticated` permissions and JSON rendering by default. Registration and login are public exceptions. Admin-only views use DRF's `IsAdminUser` permission, which checks the authenticated database user's staff flag. Tokens do not grant permission through a client-provided role. The token permission tests use test-only probes; event APIs separately enforce staff-only writes and authenticated reads.

Access tokens use Simple JWT's five-minute default. Once a token expires, the user must log in again; refresh and logout endpoints are not implemented in this step. Frontend forms and event logic are also outside this step.

`tests/test_login.py` covers login behaviour. `tests/test_token_authentication.py` defines protected and admin-only probe views in a **test-only URL configuration**. These use the project's actual default JWT authentication; the tests do not force authentication or mock a JWT backend. Valid, invalid and expired JWTs are test data created using [Simple JWT](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/). No `/test/...` routes are added to the application.

From the repository root, install the updated dependencies and run the new tests:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe -m pytest tests/test_login.py tests/test_token_authentication.py -v --tb=short
```

**Expected current result: 20 passed.** The preserved Red commit failed because the login URL was absent and JWT authentication was not enabled. The Green implementation now passes all original login and token cases without changing tests. Running `python -m pytest -v` from the activated backend environment runs all 114 passing backend cases.

Registration review: its existing field validation, password validators, password hashing, write-only secrets and explicit customer flags already meet this stage's requirements, so no registration refactor was made. Its generated internal username means login must find the user by email rather than asking visitors for a username. Email uniqueness remains validated by the registration API.

## Git commits and AI co-authorship

Every AI-assisted commit must describe the assistance and end with the actual tool's attribution. Codex-assisted commits use this exact trailer, with **two empty lines before it**:

```text
chore: initialize project and TDD tooling

Used Codex to scaffold the project and configure development tools.


Co-authored-by: Codex <codex@users.noreply.github.com>
```

Use `git -c commit.cleanup=verbatim commit -F <message-file>` to preserve the required spacing. The local commit-message hook validates the final trailer and spacing. Git hooks/config are local to each clone, so run the setup commands above after cloning. Codex-specific instructions for future development and pushes are recorded in `AGENTS.md`.

The user has requested that completed commits, including intentional Red stages for review, continue to be pushed. Preserve the separate Red and Green commits and their AI co-authorship; do not squash away the test-first history.

Preserve every assessment conversation using the tool's official, unedited export or a public share link in `prompts/`. Codex CLI documents this command after the current turn finishes:

```text
/export prompts/codex-setup.md
```

This is an interactive Codex CLI command, not a PowerShell command. Desktop export/share controls depend on the app surface. See [official OpenAI documentation](https://learn.chatgpt.com/docs/developer-commands) and `prompts/README.md`. Refresh exports before final submission. Do not rewrite exports or replace them with summaries. If the tool cannot export, the assessment permits a complete verbatim copy of the conversation, naming the tool. Do not publish internal runtime logs as user-facing chat exports.

**Pending:** The active setup conversation has not yet been exported. It must be saved after this turn finishes; `prompts/README.md` is guidance, not a substitute for the required history. The final submission also needs actual tests, a test report and application screenshots.

## My AI Usage

**Tool used:** Codex by OpenAI.

**How it has been used so far:** I asked Codex to read the assessment and FAQ, assess my selected stack, and set up the Django/PostgreSQL and React/TypeScript/Vite/Tailwind project without implementing features. Codex configured test runners and coverage tooling, wrote setup instructions and persistent assessment rules, and added a commit-attribution check. All of this assistance is disclosed in the initial commit. The React starter was generated with Vite's official scaffolding tool. Exporting this active conversation into `prompts/` is still pending; no summary is being presented as the required history.

**Database follow-up:** After I confirmed my local PostgreSQL installation and database name, Codex removed the Docker setup, configured `event_booking` and the separate `test_event_booking` database, applied Django's built-in migrations, and added an integration check for test database isolation. My existing local credentials remain in the ignored `.env` file.

**Frontend work:** I provided two visual references. Codex wrote failing interaction tests, then built the entry screen and event hero with responsive layouts, floating ticket cards, a rotating pink ticket badge, a mobile navigation menu, and native accessible dialogs. Codex used OpenAI's built-in image generation tool to create the two stage photographs listed below. These are promotional illustrations, not a live event inventory. Per-task reports were removed at my request; the final submission will have an automated test report.

**Registration tests:** At my request, Codex wrote the registration tests before implementation, ran them and confirmed that all 17 cases fail because the API URL does not exist. It documented each group and the command to run them. No registration page, endpoint, serializer, user model or migration was added in this Red step. English-only copy and the purple page aesthetic are recorded for the later implementation.

**Registration implementation:** After I requested the Green step, Codex added the registration serializer, public API view and URL using Django's existing user model, password validators and password hashing. All 17 original registration cases pass unchanged. No frontend page, login, token issuing or other backend module was added, and no per-task report was generated.

**Login tests:** Codex reviewed registration without refactoring it, defined the email/password login and customer/admin behaviour, and wrote 20 failing login/JWT cases before implementation. Simple JWT was added to generate signed test tokens; token-authentication tests use protected views that exist only in the test URL configuration. No login view, application URL or JWT settings were added. The registration Green commit was pushed, and continuous pushes are now part of the development agreement.

**Login implementation:** After I requested the Green step, Codex added email/password login using Django authentication, issued access tokens using Simple JWT, and enabled JWT authentication and protected-by-default APIs. It ran all 38 backend cases successfully without changing any test files, reviewed the implementation, and checked Django configuration and migrations. No frontend forms, event management, refresh/logout endpoints or per-task reports were added.

**Event management tests:** Codex wrote event API, permission, validation, seat-addition and search tests before implementation, including persistence and invalid-request checks. Existing tests and the unrelated local registration-test edit are preserved.

**Event management implementation:** Codex added the event model/migration, staff-only writes and seat additions, authenticated upcoming lists, and validated ORM search filters. The full backend suite passed all 114 cases with the original tests preserved. Codex applied the development migration, checked Django configuration/migration consistency and reviewed the code without an unnecessary refactor. Booking and frontend work remain outside this step.

**Workflow reflection at this stage:** AI helped turn the selected stack and assessment requirements into a repeatable development setup. The infrastructure check verifies Django's existing database behavior; it is not being presented as a feature Red/Green cycle. Feature TDD commits preserve failing tests followed by their passing implementations for registration, login and event management. This section will be updated as later modules are built and checked; it does not claim a completed application or a personal review that has not happened.

The required conversation exports in `prompts/` must preserve the actual assessment history available at each export, rather than an edited account of it.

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

## Next small step

Event management/search is complete for the agreed contract. Stop before booking and frontend development as requested; the next module awaits the user's choice.


## Event management and search

`tests/test_events.py` verifies real JWT-protected event APIs against PostgreSQL.
The endpoints follow the assessment: `POST /api/events`, `GET /api/events`,
`GET /api/events/search`, `PUT /api/events/<id>`, `DELETE /api/events/<id>` and
`POST /api/events/<id>/add-seats` with `{"seats": 50}`. Writes require a staff
admin; reads require authentication. Event fields are `id` (server-generated),
`event_code` (unique, case-sensitive, surrounding whitespace trimmed), `name`, `venue`, `category`, `date_time` (ISO datetime),
`ticket_price` (decimal with two places) and `available_seats` (nonnegative JSON integer).
Free events and zero available seats are valid; seat additions must be positive
JSON integers. Rejected requests must preserve existing data.

List and search return upcoming events ordered by start time then ID. Search
parameters are `name` and `venue` (case-insensitive contains), `category`
(case-insensitive exact match), `date_from`, `date_to` (inclusive ISO calendar
dates in Asia/Kolkata), and `min_price`, `max_price` (inclusive decimal bounds).
Filters combine with AND. Malformed values and reversed ranges return field
validation errors. No booking or frontend work is included.

Run from `backend`:

```powershell
..\.venv\Scripts\python.exe -m pytest tests/test_events.py -v --tb=short
```

The preserved Red commit `dfe291c` produced **76 failed event cases and 38 passing existing cases**, before the event app, table, migration and endpoints existed. The Green implementation passes all **114 cases**, with no changes to the Red tests or pre-existing tests. No per-task report was generated.

`events/models.py` uses a generated primary key, a database unique constraint for
codes, a decimal price with a nonnegative database check, and a nonnegative
integer seat column. Categories remain free text, so the assessment examples do
not impose a fixed catalogue. Admins can maintain past records, but upcoming
lists/search always exclude them. Prices support two decimal places and up to
99,999,999.99; seats support 0 through 2,147,483,647. Add-seat validation also
rejects a total beyond that column limit, leaving the original count unchanged.

`EventSerializer` uses DRF model validation and uniqueness checks. Seat fields
require JSON integer numbers, rejecting booleans, fractional values and strings.
`EventSearchSerializer` validates query values and range order; the view applies
simple Django ORM filters without an additional filtering dependency.
`EventViewSet` uses DRF create/list/update/delete mixins and backend permission
classes. Existing registration/login implementation code is unchanged. Review
found no useful structural refactor for this small module.

`events/migrations/0001_initial.py` creates the table and constraints. It has
been applied to the local `event_booking` database; pytest independently applies
it to `test_event_booking`. For a fresh checkout, run the normal setup migration:

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py migrate
```

Example search (requires `Authorization: Bearer <access>`):

```text
GET /api/events/search?name=music&venue=ahmedabad&category=concert&date_from=2026-12-25&date_to=2026-12-25&min_price=500&max_price=1000
```

Successful create returns 201, update/add-seats return 200, and deletion returns
204. Invalid payloads/filters return 400 with field errors; missing events return
404; anonymous callers receive 401 and non-admin writes receive 403. Event codes
use normal case-sensitive uniqueness. Booking records and deletion rules for
booked events will be addressed in the booking module; this module has no
booking model or frontend changes.


### Booking TDD progress

Codex wrote and ran 20 booking cases before implementation: all 20 failed because the booking app/routes are missing. They cover quantities, seat conservation, original prices, ownership, transaction rollback and concurrent PostgreSQL requests. The user authorized completing booking, cancellation and the connected frontend in this session.

Booking Green: all 134 backend cases passed unchanged. Codex implemented atomic booking with event row locks, original-price totals, owner-scoped booking lists and protected event deletion. Admin inventory writes now acquire the same event lock. Cancellation remains a separate test-first step.

Cancellation Red: 7 failures and 2 already-passing non-disclosure/missing-resource checks, before the cancellation endpoint exists. Codex wrote restoration, ownership, start-time, repeat request, concurrent cancellation and rollback tests.

Connected frontend Red: eight API workflow tests fail against a heading-only BookingApp stub. The five original visual-prototype tests are unchanged; the production entry point will mount the connected application, while App remains a historical design preview. No frontend API functionality exists in this Red stage.

Cancellation Green: the full regression run passed 142 cases and found one stale-object error in the new test setup. That setup was corrected in a separate commit without changing assertions. All 29 booking/cancellation cases then passed, including concurrent cancellations and write-failure rollback. Codex implemented event-first row locking and atomic restoration/status changes.
