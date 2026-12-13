# getMyShow

A simple event ticket booking system for the Incubyte TDD assessment, built one module at a time.

**Current stage: login and token tests (Red).** Registration is implemented and its 17 cases pass. Twenty new cases define the expected email/password login, JWT authentication and customer/admin permissions. Login and JWT authentication have not been implemented or enabled. Frontend forms and other backend modules remain separate later steps; the entry page's buttons still show availability panels.

## Stack

- Backend: Python 3.13, Django 5.2 LTS, Django REST Framework.
- Database: PostgreSQL; Psycopg connects Django to it.
- Backend testing: pytest, pytest-django and pytest-cov.
- Frontend: React, TypeScript, Vite and Tailwind CSS.
- Frontend testing: Vitest, React Testing Library, jest-dom, user-event and jsdom; V8 coverage.
- Authentication: Simple JWT is installed for the authentication test fixtures and planned implementation. JWT authentication is not enabled yet.

Python dependencies are pinned in `backend/requirements.txt`; `backend/requirements.in` lists direct dependencies. Frontend versions are locked in `frontend/package-lock.json`.

## Structure

```text
backend/
  accounts/         Registration serializer and API view
  config/           Django configuration and registration route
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

The backend listens on `http://127.0.0.1:8000`. Its registration API accepts `POST /api/auth/register`. The root URL returns a 404 because there is no backend homepage. The existing Django migrations initialize the framework/user tables; registration requires no additional model or migration.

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

The PostgreSQL integration check verifies the active test database is `test_event_booking` and an ORM write succeeds against migrated tables there. Five frontend interaction tests cover registration/sign-in panels, all nine assessment navigation actions, the ticket badge, and dialog cancellation. Their failing Red commit is preserved before the passing implementation. All 17 registration API cases now pass unchanged, with their original Red commit preserved in history.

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

`accounts/views.py` exposes a public JSON-only create endpoint, registered in `config/urls.py`. It does not log the user in, issue tokens, or implement another module.

## Login and JWT tests: the Red step

The planned endpoint is `POST /api/auth/login` with `email` and `password`. Email lookup is case-insensitive. Successful login returns `200 OK` with an `access` JWT and a `user` object containing `id`, `full_name`, `email` and `role`. Passwords and password hashes must not be returned. Requests to protected APIs use `Authorization: Bearer <access>`.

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

Incorrect passwords, unknown emails and inactive accounts all use the same generic error: `Invalid email or password.` Roles and permissions come from Django's database staff flag (`is_staff`), not a role submitted by the caller. Admins do not need to be superusers. Refresh, logout, frontend forms and event logic are outside this step.

`tests/test_login.py` covers login behaviour. `tests/test_token_authentication.py` defines protected and admin-only probe views in a **test-only URL configuration**. These use the project's actual default authentication classes; the tests do not force authentication or mock a JWT backend. Valid, invalid and expired JWTs are test data created using [Simple JWT](https://django-rest-framework-simplejwt.readthedocs.io/en/stable/). Installing the library does not enable authentication. No `/test/...` routes are added to the application.

From the repository root, install the updated dependencies and run the new tests:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe -m pytest tests/test_login.py tests/test_token_authentication.py -v --tb=short
```

**Expected current result: 20 failed.** The login URL is absent and returns 404. The protected probe views currently use REST Framework's session/basic defaults, which do not accept Bearer JWTs and return 403; the JWT contract expects 200 for valid credentials or 401 for authentication failure. Invalid tokens are already denied by the existing defaults; the Red cases do not imply that they are currently accepted. No login endpoint, token issuing or JWT authentication settings have been implemented.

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

**Workflow reflection at this stage:** AI helped turn the selected stack and assessment requirements into a repeatable development setup. The infrastructure check verifies Django's existing database behavior; it is not being presented as a feature Red/Green cycle. Feature TDD evidence will come from writing a failing test before each implementation and preserving the subsequent passing implementation in Git. This section will be updated as later modules are built and checked; it does not claim a completed application or a personal review that has not happened.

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

Review the login/JWT Red cases. Implement the login endpoint and enable JWT authentication only when the user requests the Green step. Frontend registration/login forms, events, search, booking and cancellation remain separate later steps.
