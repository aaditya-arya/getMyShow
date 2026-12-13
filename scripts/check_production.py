"""Validate production settings with disposable values, never a real hosted DB."""

import importlib.util
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def main():
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("DJANGO_", "POSTGRES_")) and key != "DATABASE_URL"}
    env.update({
        "DJANGO_SETTINGS_MODULE": "config.production", "DJANGO_SECRET_KEY": secrets.token_urlsafe(64),
        "DJANGO_ALLOWED_HOSTS": "127.0.0.1", "DJANGO_CORS_ALLOWED_ORIGINS": "https://getmyshow.example",
        "DATABASE_URL": "postgresql://check:unused@database.example/getmyshow?sslmode=require",
        "DJANGO_TRUST_PROXY_HTTPS": "true",
    })
    result = subprocess.run([sys.executable, "manage.py", "check", "--deploy", "--fail-level", "WARNING"], cwd=ROOT / "backend", env=env)
    if result.returncode:
        return result.returncode
    if os.name == "nt" or importlib.util.find_spec("gunicorn") is None:
        print("Production settings pass. Gunicorn runtime smoke requires Linux/Unix and runs in CI.")
        return 0
    with socket.socket() as available:
        available.bind(("127.0.0.1", 0))
        port = available.getsockname()[1]
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as log:
        process = subprocess.Popen([sys.executable, "-m", "gunicorn", "--bind", f"127.0.0.1:{port}",
            "--workers", "1", "config.wsgi:application"], cwd=ROOT / "backend", env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 30
            while True:
                try:
                    # A trusted local proxy forwards HTTPS. This protected URL
                    # must return 401 without opening a database connection.
                    with urlopen(Request(f"http://127.0.0.1:{port}/api/events", headers={"X-Forwarded-Proto": "https"}), timeout=1):
                        raise AssertionError("Protected API unexpectedly allowed anonymous access")
                except HTTPError as response:
                    assert response.code == 401
                    assert response.headers["X-Content-Type-Options"] == "nosniff"
                    assert "max-age=" in response.headers["Strict-Transport-Security"]
                    print("Gunicorn production WSGI smoke passed: protected API 401 and HTTPS security headers.")
                    return 0
                except (URLError, TimeoutError):
                    if time.monotonic() > deadline or process.poll() is not None:
                        log.seek(0); print(log.read())
                        raise RuntimeError("Gunicorn did not become ready")
                    time.sleep(.1)
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill(); process.wait()


if __name__ == "__main__":
    raise SystemExit(main())
