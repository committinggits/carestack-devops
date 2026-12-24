# Amazon Connect Integration Design Note (Virtual Clinic Pattern)

In a virtual-first medical practice, **Amazon Connect** commonly handles inbound patient calls, SMS reminders, and care-coordinator queues. To avoid unnecessary cloud telephony costs in the local portfolio build, this note documents how Connect integrates cleanly with CareStack:

```text
Patient Call -> Amazon Connect Contact Flow -> AWS Lambda (API Proxy) -> CareStack POST /api/v1/intake
```

1. **Contact Flow:** Captures patient callback alias, symptom region, and urgency.
2. **Lambda Integration:** Calls CareStack over an internal ALB / private VPC endpoint using a scoped IAM/API token stored in AWS Secrets Manager.
3. **Observability:** CareStack emits `carestack_intake_submissions_total{severity, pain_region}` to Prometheus so ops teams can spot call-volume spikes in Grafana.
4. **Failure Mode:** If CareStack `/readyz` returns `503`, the Lambda falls back to an SQS dead-letter queue so no intake request is dropped.
