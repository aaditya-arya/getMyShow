# getMyShow

A simple event ticket booking system for the Incubyte TDD assessment, built one module at a time.

**Current stage: project setup only.** The React page is a placeholder and Django has no product endpoints. Registration, login, events, booking, cancellation and admin controls have not been implemented. No business tests or feature coverage are claimed at this stage.

## Stack

- Backend: Python 3.13, Django 5.2 LTS, Django REST Framework.
- Database: PostgreSQL; Psycopg connects Django to it.
- Backend testing: pytest, pytest-django and pytest-cov.
- Frontend: React, TypeScript, Vite and Tailwind CSS.
- Frontend testing: Vitest, React Testing Library, jest-dom, user-event and jsdom; V8 coverage.
- Authentication: token-based authentication is required by the assessment. JWT will be added during the authentication module.

Python dependencies are pinned in `backend/requirements.txt`; `backend/requirements.in` lists direct dependencies. Frontend versions are locked in `frontend/package-lock.json`.

## Structure

```text
backend/
  config/           Django configuration; no feature routes yet
  tests/            Database isolation check and upcoming module tests
frontend/
  src/              React placeholder and test-runner setup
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

The backend listens on `http://127.0.0.1:8000`. No product API routes are registered yet; a root request may show Django's development welcome page or a 404. The built-in migrations only initialize Django's framework tables.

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

The initial setup commit had zero tests. A PostgreSQL integration check now verifies the active test database is `test_event_booking` and an ORM write succeeds against migrated tables there. This checks infrastructure, not registration or other product behavior; there are still no business tests. Frontend tests remain empty, so Vitest exits with code 1. Do not describe an empty suite as passing or permanently hide it with `--passWithNoTests`. Coverage will become meaningful as product behavior is added.

Run meaningful tests during development and share interim results in chat. Do not create a separate report for each task. Generate the final automated test report and application screenshots for submission once the required modules are complete. Generated test reports and coverage output are ignored by Git until the final submission artifact is deliberately added. CI/CD and deployment are optional follow-up work.

## Git commits and AI co-authorship

Every AI-assisted commit must describe the assistance and end with the actual tool's attribution. Codex-assisted commits use this exact trailer, with **two empty lines before it**:

```text
chore: initialize project and TDD tooling

Used Codex to scaffold the project and configure development tools.


Co-authored-by: Codex <codex@users.noreply.github.com>
```

Use `git -c commit.cleanup=verbatim commit -F <message-file>` to preserve the required spacing. The local commit-message hook validates the final trailer and spacing. Git hooks/config are local to each clone, so run the setup commands above after cloning. Codex-specific instructions for future development and pushes are recorded in `AGENTS.md`.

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

**Workflow reflection at this stage:** AI helped turn the selected stack and assessment requirements into a repeatable development setup. The infrastructure check verifies Django's existing database behavior; it is not being presented as a feature Red/Green cycle. Feature TDD evidence will come from writing a failing test before each implementation and preserving the subsequent passing implementation in Git. This section will be updated as later modules are built and checked; it does not claim a completed application or a personal review that has not happened.

The required conversation exports in `prompts/` must preserve the actual assessment history available at each export, rather than an edited account of it.

## Next small step

**User registration**, starting with a failing backend test for `POST /api/auth/register`, then the smallest passing implementation. Login/JWT follows as a separate step; events, search, booking and cancellation come later. No product features are implemented yet.
