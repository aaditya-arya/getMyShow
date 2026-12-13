"""Production settings must be isolated from the developer's local .env."""

import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from django.test import override_settings
from rest_framework.test import APIClient


def production_settings(**changes):
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("DJANGO_", "POSTGRES_")) and key != "DATABASE_URL"}
    env.update({
        "DJANGO_SETTINGS_MODULE": "config.production",
        "DJANGO_SECRET_KEY": "test-only-unique-production-key-0123456789-ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "DJANGO_ALLOWED_HOSTS": "api.getmyshow.example",
        "DJANGO_CORS_ALLOWED_ORIGINS": "https://getmyshow.example",
        "DATABASE_URL": "postgresql://gms:test%23pass@database.example:5432/getmyshow?sslmode=verify-full",
    })
    for key, value in changes.items():
        if value is None:
            env.pop(key, None)
        else:
            env[key] = value
    code = '''
import json, os
from django.conf import settings as s
db=s.DATABASES['default']
print(json.dumps(dict(debug=s.DEBUG, hosts=s.ALLOWED_HOSTS,
    redirect=s.SECURE_SSL_REDIRECT, secure_session=s.SESSION_COOKIE_SECURE,
    secure_csrf=s.CSRF_COOKIE_SECURE, hsts=s.SECURE_HSTS_SECONDS,
    proxy=s.SECURE_PROXY_SSL_HEADER, cors=s.CORS_ALLOWED_ORIGINS,
    name=db['NAME'], host=db['HOST'], ssl=db['OPTIONS']['sslmode'],
    parsed_password=db['PASSWORD']=='test#pass', local_password_loaded='POSTGRES_PASSWORD' in os.environ)))
'''
    return subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parents[1],
                          env=env, text=True, capture_output=True, timeout=15)


def test_production_uses_hosted_postgres_tls_and_ignores_local_env():
    result = production_settings(DJANGO_DEBUG="true")
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["debug"] is False
    assert data["hosts"] == ["api.getmyshow.example"]
    assert data["redirect"] and data["secure_session"] and data["secure_csrf"]
    assert data["hsts"] > 0
    assert data["proxy"] is None
    assert data["cors"] == ["https://getmyshow.example"]
    assert data["name"] == "getmyshow" and data["host"] == "database.example"
    assert data["ssl"] == "verify-full" and data["parsed_password"]
    assert not data["local_password_loaded"]


@pytest.mark.parametrize("changes", [
    {"DJANGO_SECRET_KEY": "short"}, {"DJANGO_ALLOWED_HOSTS": "*"},
    {"DJANGO_ALLOWED_HOSTS": None}, {"DATABASE_URL": None},
    {"DATABASE_URL": "sqlite:///unsafe.sqlite3"},
    {"DATABASE_URL": "postgresql://gms:test@database.example/db?sslmode=disable"},
    {"DJANGO_CORS_ALLOWED_ORIGINS": "*"},
    {"DJANGO_CORS_ALLOWED_ORIGINS": "http://getmyshow.example"},
])
def test_production_rejects_insecure_or_missing_configuration(changes):
    result = production_settings(**changes)
    assert result.returncode != 0
    assert "ImproperlyConfigured" in result.stderr


def test_proxy_https_trust_requires_explicit_opt_in():
    result = production_settings(DJANGO_TRUST_PROXY_HTTPS="true")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["proxy"] == ["HTTP_X_FORWARDED_PROTO", "https"]


@override_settings(CORS_ALLOWED_ORIGINS=["https://getmyshow.example"])
def test_allowed_frontend_can_preflight_bearer_requests():
    response = APIClient().options("/api/events", HTTP_ORIGIN="https://getmyshow.example",
        HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST", HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type")
    assert response.status_code == 200
    assert response["Access-Control-Allow-Origin"] == "https://getmyshow.example"
    assert "authorization" in response["Access-Control-Allow-Headers"].lower()
    assert "Access-Control-Allow-Credentials" not in response


@override_settings(CORS_ALLOWED_ORIGINS=["https://getmyshow.example"])
def test_unlisted_origin_receives_no_cors_permission():
    response = APIClient().options("/api/events", HTTP_ORIGIN="https://unlisted.example",
        HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST")
    assert "Access-Control-Allow-Origin" not in response


@override_settings(CORS_ALLOWED_ORIGINS=["https://getmyshow.example"])
def test_cors_does_not_bypass_api_authentication():
    response = APIClient().get("/api/events", HTTP_ORIGIN="https://getmyshow.example")
    assert response.status_code == 401
    assert response["Access-Control-Allow-Origin"] == "https://getmyshow.example"
