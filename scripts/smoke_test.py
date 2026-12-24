#!/usr/bin/env python3
"""Smoke test for the CareStack Intake API (local or remote URL)."""

import argparse
import json
import sys
import urllib.error
import urllib.request


def request_json(url: str, method: str = "GET", body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw = resp.read().decode("utf-8")
        return resp.status, json.loads(raw) if raw.startswith("{") or raw.startswith("[") else raw


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify CareStack API endpoints.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="API base URL")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    checks = [
        ("Liveness /healthz", lambda: request_json(f"{base}/healthz")),
        ("Readiness /readyz", lambda: request_json(f"{base}/readyz")),
        ("Metrics /metrics", lambda: request_json(f"{base}/metrics")),
    ]

    for label, fn in checks:
        try:
            code, payload = fn()
            if code != 200:
                print(f"[FAIL] {label}: HTTP {code}")
                return 1
            if "Metrics" in label and "carestack_http_requests_total" not in str(payload):
                print(f"[FAIL] {label}: expected metric missing")
                return 1
            print(f"[PASS] {label} (HTTP {code})")
        except urllib.error.URLError as exc:
            print(f"[FAIL] {label}: {exc}")
            return 1

    sample = {
        "patient_alias": "smoke-test-patient",
        "pain_region": "shoulder",
        "severity": "low",
        "notes": "Automated smoke test record (synthetic)",
    }
    code, created = request_json(f"{base}/api/v1/intake", method="POST", body=sample)
    if code != 201 or "id" not in created:
        print(f"[FAIL] POST /api/v1/intake: HTTP {code}")
        return 1
    print(f"[PASS] POST /api/v1/intake (id={created['id']})")

    code, fetched = request_json(f"{base}/api/v1/intake/{created['id']}")
    if code != 200 or fetched.get("id") != created["id"]:
        print(f"[FAIL] GET /api/v1/intake/{{id}}: HTTP {code}")
        return 1
    print("[PASS] GET /api/v1/intake/{id}")

    print("\nAll CareStack smoke tests passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
