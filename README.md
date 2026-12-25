# CareStack — HIPAA-Aligned Virtual Clinic DevOps Platform (Local-First)

[![CI — Test, Scan & Validate](https://github.com/committinggits/carestack-devops/actions/workflows/ci.yml/badge.svg)](https://github.com/committinggits/carestack-devops/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

CareStack is a synthetic virtual-clinic musculoskeletal intake platform built to demonstrate production DevOps fundamentals **100% locally ($0 cost)**, with a modular Terraform and Kustomize path to **AWS (`VPC`, `IAM`, `S3`, `RDS`, `ECR`, `EKS`, `ALB`) + Cloudflare DNS**.

> **Data Notice:** All intake payloads are strictly synthetic demo records. Do not store real PHI.

---

## Architecture Overview

```mermaid
flowchart LR
    Client["Client / Smoke Test"] --> API["CareStack FastAPI\n(Non-Root UID 10001, Read-Only FS)"]
    API --> DB["PostgreSQL 16\n(StatefulSet + 1Gi PVC)"]
    Prom["Prometheus\n(15s Scrape + Alerts)"] -->|"/metrics"| API
    Graf["Grafana\n(Dashboard as Code)"] --> Prom
    GHA["GitHub Actions CI\n(pytest, Trivy, Checkov, Kustomize)"] -.->|"Validates"| API
    Argo["Argo CD\n(GitOps selfHeal + prune)"] -.->|"Reconciles k8s/"| API
    TF["Terraform Modules\n(VPC, S3, IAM, Cloudflare)"] -.->|"Tested Locally"| LS["LocalStack / AWS"]
```

---

## Tech Stack
- **Application:** Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 16 (`/healthz`, `/readyz`, `/metrics`, `/api/v1/intake`)
- **Containers:** Multi-stage non-root `Dockerfile`, Docker Compose (`read_only`, `/tmp` `tmpfs`, `no-new-privileges`, segmented `backend` & `monitoring` networks)
- **Kubernetes & GitOps:** `Kustomize` (`local` + `aws-eks` overlays), Pod Security `restricted`, default-deny `NetworkPolicy`, `HPA` (2→5 replicas), `StatefulSet` + `PVC`, **Argo CD**
- **Observability:** **Prometheus** (`/metrics` + sustained `5m` alert rules) + **Grafana** (auto-provisioned datasource + dashboard JSON)
- **CI/CD & Security Scanning:** **GitHub Actions** (`pytest`, Docker build + pinned **Trivy** container scan, `terraform validate` + **Checkov**, `kustomize`) + cloud-ready **ECR OIDC** workflow
- **IaC:** Modular **Terraform** (`vpc`, `storage`, `iam`, `cloudflare`) + **LocalStack** for `$0` local AWS API emulation
- **Compliance & Ops:** HIPAA-aligned controls mapping, Amazon Connect design note, Deployment/Rollback SOP, and `kubectl` troubleshooting runbook

---

## Local Quickstart

### 1. Check workstation tools
```powershell
.\scripts\setup_check.ps1
```

### 2. Run with Docker Compose (API + PostgreSQL + Prometheus + Grafana)
```powershell
docker compose up --build -d
python .\scripts\smoke_test.py
```
- **API Swagger Docs:** http://localhost:8000/docs
- **Prometheus:** http://localhost:9090 (**Status → Target health** & **Rule health**)
- **Grafana:** http://localhost:3000 (`admin` / `admin`) — import `monitoring/grafana/dashboards/carestack-dashboard.json`

### 3. Deploy to Local Kubernetes (Docker Desktop / `kind` / `k3s`)
```powershell
docker build -t carestack-api:1.0.0 .\app
kubectl apply -k k8s\overlays\local
kubectl get pods,svc,pvc,networkpolicy -n carestack
```
Verify end-to-end via port-forward:
```powershell
kubectl port-forward -n carestack svc/carestack-api 8080:80
# In a second terminal:
python .\scripts\smoke_test.py --base-url http://127.0.0.1:8080
```

### 4. Run LocalStack + Terraform (Optional — requires `terraform` CLI)
```powershell
docker compose -f docker-compose.localstack.yml up -d
cd terraform\envs\localstack
terraform init
terraform plan
terraform apply
```

### 5. Run Unit Tests & Manifest Checks
```powershell
cd app && python -m pytest -v
kubectl kustomize k8s\overlays\local > $null
kubectl kustomize k8s\overlays\aws-eks > $null
```

---

## Documentation & Runbooks
- [HIPAA-Aligned Controls Mapping](docs/compliance-mapping.md)
- [Amazon Connect Integration Design Note](docs/amazon-connect-integration.md)
- [Deployment & Rollback SOP](docs/runbooks/deployment-sop.md)
- [`kubectl` Troubleshooting Runbook](docs/runbooks/kubectl-troubleshooting.md)
