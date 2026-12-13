---
name: cloud-posture
description: Cloud security posture review for AWS, GCP or Azure - identity, network, data, logging, IaC. 클라우드 보안 점검, 클라우드 설정 검토.
---
# Cloud posture

- Identity: MFA, no daily root/owner use, least-privilege roles, key rotation, SSO.
- Network: private by default; no 0.0.0.0/0 on admin ports; segmented environments.
- Data: encryption at rest/in transit, KMS key policies, backups with tested restore, no public buckets.
- Logging: audit logs on and centralized, retention per policy, alerts on high-risk events.
- IaC: changes through review, drift detection, policy-as-code.
Prefer the provider's own posture tool output as evidence; report like `dev-code-review`.
