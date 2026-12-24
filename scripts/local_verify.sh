#!/usr/bin/env bash
set -euo pipefail

echo "=== CareStack Local Verification (Bash) ==="

echo "[1/3] Checking Compose config..."
docker compose config --quiet

echo "[2/3] Checking Kustomize overlays..."
kubectl kustomize k8s/overlays/local >/dev/null
kubectl kustomize k8s/overlays/aws-eks >/dev/null

echo "[3/3] Running API smoke tests..."
python3 scripts/smoke_test.py --base-url "${BASE_URL:-http://127.0.0.1:8000}"

echo "All local checks passed."
