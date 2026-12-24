# CareStack — HIPAA-Aligned Virtual Clinic DevOps Platform (Local-First)

CareStack is a synthetic virtual-clinic musculoskeletal intake platform built to demonstrate production DevOps fundamentals **100% locally ($0 cost)**, with a documented migration path to **AWS (`VPC`, `IAM`, `S3`, `RDS`, `ECR`, `EKS`, `ALB`) + Cloudflare DNS**.

> **Data Notice:** All intake payloads are strictly synthetic demo records. Do not store real PHI.

## Tech Stack
- **Application:** Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 16
- **Containers:** Multi-stage non-root `Dockerfile`, Docker Compose (`read_only`, `no-new-privileges`)
- **Kubernetes & GitOps:** `Kustomize` (`local` + `aws-eks` overlays), Pod Security `restricted`, `NetworkPolicy`, `HPA`, `StatefulSet` + `PVC`, **Argo CD**
- **Observability:** **Prometheus** (`/metrics` + alert rules) + **Grafana** (auto-provisioned datasource + dashboard JSON)
- **CI/CD & Security Scanning:** **GitHub Actions** (`pytest`, Docker build, **Trivy**, `terraform validate`, **Checkov**, `kustomize`) + cloud-ready **ECR OIDC** workflow
- **IaC:** Modular **Terraform** (`vpc`, `storage`, `iam`, `cloudflare`) + **LocalStack** for $0 local AWS API emulation
- **Compliance & Ops:** HIPAA-aligned controls mapping, Amazon Connect design note, Deployment/Rollback SOP, and `kubectl` troubleshooting runbook

## Local Quickstart

### 1. Check workstation tools
```powershell
.\scripts\setup_check.ps1
```

### 2. Start the full local stack (API + PostgreSQL + Prometheus + Grafana)
```powershell
docker compose up --build -d
python .\scripts\smoke_test.py
```
- **API Swagger Docs:** http://localhost:8000/docs
- **Prometheus:** http://localhost:9090
- **Grafana:** http://localhost:3000 (`admin` / `admin`) — import `monitoring/grafana/dashboards/carestack-dashboard.json`

### 3. Run LocalStack + Terraform (Optional — requires `terraform` CLI)
```powershell
docker compose -f docker-compose.localstack.yml up -d
cd terraform\envs\localstack
terraform init
terraform plan
terraform apply
```

### 4. Validate Kubernetes Manifests
```powershell
kubectl kustomize k8s\overlays\local
kubectl kustomize k8s\overlays\aws-eks
```

### 5. Run Unit Tests
```powershell
cd app
python -m pytest -v
```
