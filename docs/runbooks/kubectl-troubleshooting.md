# Runbook: `kubectl` Troubleshooting SOP

Use this quick triage checklist whenever a CareStack pod or endpoint fails in Kubernetes.

## 1. Check Workload Status
```bash
kubectl get pods,svc,pvc,networkpolicy -n carestack
kubectl get events -n carestack --sort-by=.lastTimestamp
```

## 2. Inspect Failing Pods
```bash
kubectl describe pod -n carestack <pod-name>
kubectl logs -n carestack <pod-name> --tail=100
kubectl logs -n carestack <pod-name> --previous
```

## 3. Common Failure Modes
| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| `ImagePullBackOff` | Local image not loaded into `kind` cluster | Run `kind load docker-image carestack-api:1.0.0` |
| `Readiness probe failed (503)` | Postgres pod not ready or bad `DATABASE_URL` secret | Check `postgres-0` logs & `carestack-db-secret` |
| `CreateContainerConfigError` | Missing ConfigMap or Secret key | Re-apply `kubectl apply -k k8s/overlays/local` |
| `Traffic blocked` | `NetworkPolicy` missing ingress rule | Confirm pod labels match `app: carestack-api` |

## 4. Fast Local Verification
```bash
kubectl port-forward -n carestack svc/carestack-api 8000:80
python scripts/smoke_test.py --base-url http://127.0.0.1:8000
```
