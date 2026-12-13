# Deployment preparation

The local application is the submission priority. This prepares a Linux WSGI API
and a separately hosted static frontend; no hosted resources or credentials have
been created. Keep the existing local `.env` and PostgreSQL configuration unchanged.

## Backend

Use Python 3.13 and a managed PostgreSQL database. Set private environment variables
in the hosting platform, using [production.env.example](production.env.example) as
the names/template. Production deliberately does not load the local `.env` file.

| Variable | Value |
| --- | --- |
| `DJANGO_SETTINGS_MODULE` | `config.production` |
| `DJANGO_SECRET_KEY` | A new random secret, at least 50 characters; keep private |
| `DJANGO_ALLOWED_HOSTS` | API hostnames separated by commas; no scheme or wildcard |
| `DATABASE_URL` | Provider's PostgreSQL URL with URL-encoded credentials and TLS |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Exact HTTPS frontend origin(s), comma-separated, no paths/trailing slash |
| `DJANGO_TRUST_PROXY_HTTPS` | `true` only behind an isolated trusted proxy sanitizing X-Forwarded-Proto |
| `PORT` | Listening port supplied by the host |

Generate a private secret on your own machine with
`python -c "import secrets; print(secrets.token_urlsafe(64))"`; store it in the
host's secret settings, never in Git or frontend variables. Use a dedicated database
role and the provider's backup controls. TLS is mandatory; `sslmode=require` is
the minimum. Use `verify-full` with provider certificate instructions where supported.

From the repository root on the Linux host:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r backend/requirements-production.txt
cd backend
../.venv/bin/python manage.py migrate --noinput
../.venv/bin/python manage.py collectstatic --noinput
../.venv/bin/python manage.py check --deploy --fail-level WARNING
../.venv/bin/gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 2 --access-logfile -
```

Set environment variables before these commands. Provision an admin once with
`../.venv/bin/python manage.py createsuperuser`, using a unique email, then log in
through the React application. No default admin password or seeded events exist.

The host must terminate HTTPS and allow application traffic only through its
trusted proxy. Enable proxy trust only after confirming that it strips/replaces
client-supplied forwarded-protocol headers. Otherwise leave it false and configure
an appropriate HTTPS ingress. HSTS includes subdomains/preload: use an API hostname
whose subdomains are also HTTPS. Do not use Django `runserver` or Vite preview as
production servers. Gunicorn runs on Linux/Unix, not native Windows.

The backend is JSON-only; there is no Django admin HTML or uploaded media. The
React host serves the frontend assets. If later serving backend static files,
configure the host/reverse proxy to serve `backend/staticfiles/` after collectstatic.

## Frontend

Build with Node 24.x and set the public build-time variable:

```bash
export VITE_API_BASE_URL=https://api.your-domain.example
cd frontend
npm ci
npm run build
```

Publish `frontend/dist/` on a static HTTPS host. Set its exact origin in the backend's
`DJANGO_CORS_ALLOWED_ORIGINS`. For same-origin reverse proxy deployment, leave
`VITE_API_BASE_URL` empty and forward `/api` to Gunicorn. Changes to Vite environment
variables require rebuilding. Never put database credentials or Django keys in
`VITE_*` variables: those are public JavaScript configuration.

CORS allows the Authorization header for the listed frontend origins; it does not
grant API permissions. JWT and staff/ownership checks remain enforced on Django.
Cookie credentials are not enabled because this application uses Bearer tokens.

## Verification and CI

Run `.venv/Scripts/python.exe scripts/verify.py` locally (use `.venv/bin/python` on
Linux). It checks production settings with disposable values without connecting to
a hosted database. On Linux with Gunicorn installed it also starts the real WSGI
server, verifies an anonymous request receives 401 and checks HTTPS security headers.
Windows reports that Gunicorn execution requires Linux; it still runs production
configuration/CORS tests and Django's deployment security checks.

[GitHub Actions](../.github/workflows/ci.yml) installs Python/Node, a disposable
PostgreSQL service, Chromium and Gunicorn, runs the same verifier and uploads actual
reports/screenshots. No Docker installation is required on your local computer.
See the repository Actions tab for the actual remote result; a committed pipeline
does not itself prove a successful hosted run.

Hosted database connectivity, DNS, provider proxy configuration, TLS certificates
and a public live URL still require your own account/environment and have not been
verified by the local checks. The application has not been deployed by this work.
