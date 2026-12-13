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
  tests/            pytest test location for upcoming modules
frontend/
  src/              React placeholder and test-runner setup
prompts/            Location for unedited AI conversation exports
reports/            Setup verification and, later, actual test reports
scripts/            Commit-format validation
AGENTS.md           Persistent module-by-module TDD and assessment rules
compose.yaml        Local PostgreSQL service
```

## Local setup (PowerShell)

Prerequisites: Python 3.13, Node.js 24.11+ within the 24.x series, Git, and either Docker Desktop with Compose or an existing PostgreSQL installation. Commands below start at the repository root.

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

Skip `Copy-Item` if your `.env` already exists. The example values are for local development only.

Start PostgreSQL with Docker:

```powershell
docker compose up -d --wait db
```

Or create a database named `getmyshow` in an existing PostgreSQL instance and set the `POSTGRES_*` values in `.env` to match it. Django's test database user needs permission to create test databases. Application and database tests use PostgreSQL; there is no SQLite fallback.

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

The initial development machine has neither PostgreSQL nor Docker installed. Django configuration, dependency installation and the frontend can be checked here; database connectivity and migrations remain unverified locally until one database option above is available.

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

There are intentionally **zero tests** in the setup commit. Until the first module, pytest exits with code 5 and Vitest exits with code 1 because no tests exist. Do not describe these as passing feature suites or permanently hide them with `--passWithNoTests`. Coverage will become meaningful as product behavior is added.

See `reports/setup-verification.txt` for actual setup results. Generated test reports and coverage output are ignored by Git; add a reviewed test report and final application screenshots for submission after features exist. CI/CD and deployment are optional follow-up work, not part of this initial setup.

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

**Workflow reflection at this stage:** AI helped turn the selected stack and assessment requirements into a repeatable development setup. The setup does not demonstrate TDD by itself: the evidence will come from writing a failing test before each feature and preserving the subsequent passing implementation in Git. PostgreSQL has not been verified locally because this machine does not currently have PostgreSQL or Docker installed. This section will be updated as later modules are built and checked; it does not claim a completed application or a personal review that has not happened.

The required conversation exports in `prompts/` must preserve the actual assessment history available at each export, rather than an edited account of it.

## Next small step

**User registration**, starting with a failing backend test for `POST /api/auth/register`. Establish and validate the PostgreSQL connection first, then implement the smallest registration behavior. Login/JWT follows as a separate step; events, search, booking and cancellation come later. Nothing from those modules is implemented in this commit.
