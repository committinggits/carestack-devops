# HIPAA-Aligned Controls Mapping (DoD Security+ -> Healthcare Cloud)

> **Note:** CareStack uses **synthetic data only** and is an educational portfolio project, not a certified HIPAA system. This matrix shows how regulated DoD security principles (`Security+`, `NIPR/SIPR` operational discipline) map directly to healthcare cloud engineering controls.

| Security Control | CareStack Local Implementation | AWS Production Mapping |
| :--- | :--- | :--- |
| **Least-Privilege Access** | Non-root container UID `10001`, `drop: ["ALL"]`, `automountServiceAccountToken: false` | IAM **IRSA** scoped to exact S3 bucket ARN (`s3:GetObject`, `s3:PutObject`, `s3:ListBucket`) |
| **Encryption at Rest** | S3 module enforces `AES256` SSE + versioning; RDS notes encryption | AWS KMS CMKs for S3, RDS, EBS, and Secrets Manager |
| **Network Segmentation** | Docker Compose `backend` vs `monitoring` networks; K8s default-deny `NetworkPolicy` | Multi-AZ VPC with public ALB subnets and private EKS/RDS subnets |
| **No Public Storage** | `aws_s3_bucket_public_access_block` all `true` | S3 Block Public Access + VPC Gateway Endpoint |
| **Vulnerability Management** | GitHub Actions **Trivy** container scan + **Checkov** Terraform scan | ECR scan-on-push + AWS Security Hub / GuardDuty |
| **Immutable / Read-Only Runtime** | `readOnlyRootFilesystem: true` with ephemeral `/tmp` mount | Same Pod Security Standard (`restricted` namespace label) |
| **Auditability & Observability** | Structured logs, Prometheus `/metrics`, Grafana dashboard, GitOps history | CloudWatch Logs + CloudTrail + AWS Config + Prometheus/Grafana |
