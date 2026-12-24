# Runbook: Deployment & Rollback SOP

## Standard Deployment (Local / GitOps)
1. Confirm CI checks are green (`pytest`, `Trivy`, `terraform validate`, `kustomize`).
2. Tag release image (e.g., `carestack-api:1.0.1`) and update image tag in `k8s/base/api-deployment.yaml`.
3. Commit and push to `main` (Argo CD reconciles automatically), or apply manually:
   ```bash
   kubectl apply -k k8s/overlays/local
   kubectl rollout status deployment/carestack-api -n carestack
   ```
4. Run `python scripts/smoke_test.py` and confirm HTTP `200`/`201` on all checks.

## Rollback Procedure
If `/readyz` fails or 5xx error rate triggers `CareStackHighErrorRate`:
1. Roll back immediately:
   ```bash
   kubectl rollout undo deployment/carestack-api -n carestack
   kubectl rollout status deployment/carestack-api -n carestack
   ```
2. Re-run `python scripts/smoke_test.py`.
3. Revert the bad commit in Git so Argo CD does not re-apply the broken revision.
4. Log root cause and follow-up action in the incident summary.
