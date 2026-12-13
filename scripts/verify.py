"""Run the final local checks and generate a report from real test output.

Requires the normal development setup plus backend/requirements-browser.txt
and an installed browser. All browser/test records use test_event_booking.
"""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "final"
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
NPM = ["cmd.exe", "/d", "/c", "npm.cmd"] if os.name == "nt" else ["npm"]


def run(label, command, cwd):
    print(f"\nRunning {label}…", flush=True)
    with (REPORTS / f"{label}.txt").open("w", encoding="utf-8") as output:
        output.write("Command: " + subprocess.list2cmdline([str(part) for part in command]) + "\n\n")
        output.flush()
        process = subprocess.Popen(
            [str(part) for part in command], cwd=cwd,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1", "FORCE_COLOR": "0"},
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
        )
        for line in process.stdout:
            output.write(line)
            print(line, end="", flush=True)
        return process.wait()


def junit(path):
    if not path.exists():
        return None
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.findall("testsuite"))
    return {name: sum(int(suite.get(name, "0")) for suite in suites) for name in ("tests", "failures", "errors", "skipped")}


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    # Remove only stale machine reports so a failed command cannot reuse an
    # earlier passing XML result. This directory is the explicitly named target.
    for filename in ("backend-junit.xml", "frontend-junit.xml", "backend-coverage.xml", "frontend-coverage-summary.json"):
        (REPORTS / filename).unlink(missing_ok=True)
    checks = [
        ("django-check", [PYTHON, "manage.py", "check"], ROOT / "backend"),
        ("migration-consistency", [PYTHON, "manage.py", "makemigrations", "--check", "--dry-run"], ROOT / "backend"),
        ("applied-migrations", [PYTHON, "manage.py", "migrate", "--check"], ROOT / "backend"),
        ("production-settings", [PYTHON, str(ROOT / "scripts/check_production.py")], ROOT),
        ("frontend-typecheck", [*NPM, "run", "typecheck"], ROOT / "frontend"),
        ("frontend-build", [*NPM, "run", "build"], ROOT / "frontend"),
        ("frontend-lint", [*NPM, "run", "lint"], ROOT / "frontend"),
        ("frontend-tests", [*NPM, "run", "test:coverage", "--", "--reporter=default", "--reporter=junit", "--outputFile=../reports/final/frontend-junit.xml"], ROOT / "frontend"),
        ("backend-and-browser-tests", [PYTHON, "-m", "pytest", "tests", "browser_tests", "-v", "--tb=short",
            "--junitxml=../reports/final/backend-junit.xml", "--cov=accounts", "--cov=events", "--cov=bookings",
            "--cov-report=term-missing", "--cov-report=xml:../reports/final/backend-coverage.xml"], ROOT / "backend"),
    ]
    results = {label: run(label, command, cwd) for label, command, cwd in checks}
    coverage_summary = ROOT / "frontend/coverage/coverage-summary.json"
    if results["frontend-tests"] == 0 and coverage_summary.exists():
        shutil.copyfile(coverage_summary, REPORTS / "frontend-coverage-summary.json")
    backend, frontend = junit(REPORTS / "backend-junit.xml"), junit(REPORTS / "frontend-junit.xml")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    metadata = {"generated_at": datetime.now(timezone.utc).isoformat(), "source_commit": commit,
                "checks": results, "backend_and_browser": backend, "frontend": frontend}
    (REPORTS / "results.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    lines = ["# getMyShow final automated verification", "", f"Generated: {metadata['generated_at']}",
             f"Tested source commit: `{commit}`. Report artifacts are committed afterwards.", "",
             "| Check | Exit code | Result |", "| --- | --- | --- |"]
    for label, code in results.items():
        lines.append(f"| [{label}]({label}.txt) | {code} | {'PASS' if code == 0 else 'FAIL'} |")
    lines += ["", "| Suite | Tests | Failures | Errors | Skipped |", "| --- | ---: | ---: | ---: | ---: |"]
    for label, data in (("Backend + real browser", backend), ("Frontend Vitest", frontend)):
        lines.append(f"| {label} | " + (" | ".join(str(data[name]) for name in ("tests", "failures", "errors", "skipped")) if data else "unavailable | unavailable | unavailable | unavailable") + " |")
    coverage_xml = REPORTS / "backend-coverage.xml"
    if coverage_xml.exists():
        rate = float(ET.parse(coverage_xml).getroot().get("line-rate", "0")) * 100
        lines += ["", f"Backend application line coverage: **{rate:.2f}%** ([coverage XML](backend-coverage.xml))."]
    lines += ["", "Machine-readable results: [backend/browser JUnit](backend-junit.xml), [frontend JUnit](frontend-junit.xml), [run metadata](results.json).",
              "", "Backend/browser tests use PostgreSQL `test_event_booking`, never the development database. The browser test runs the production Vite build against Django's live test server with real JWTs and APIs. It exercises admin create/edit/add seats/delete, registration/login, search, sold-out states, booking, cancellation, protected deletion and expired sessions; it asserts mobile layout width and no uncaught browser JavaScript errors.",
              "", "Concurrency tests use independent PostgreSQL connections for simultaneous bookings and duplicate cancellations. Failure-injection tests check atomic rollback. These are bounded integration cases, not a production load test.",
              "", "[Application screenshots](../../docs/screenshots/) are captured by the browser test from real disposable test records. Frontend Vitest coverage measures component tests; browser coverage is not included in those frontend coverage numbers.",
              "", "Reproduce from the repository root: `python scripts/verify.py` after installing normal dependencies and `backend/requirements-browser.txt`. Windows uses installed Microsoft Edge by default; see README for Chromium instructions.",
              "", "Deployment and complete official AI conversation exports are outside this automated run and remain separate submission checks.", ""]
    (REPORTS / "test-report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\nReport: {REPORTS / 'test-report.md'}", flush=True)
    return 1 if any(results.values()) else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
