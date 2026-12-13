---
name: dev-security-review
description: Defensive technical security check of code and configs - OWASP Top 10, authz/IDOR, injection, secrets, SSRF, dependencies, threat model. 기술적 보안, 시큐어 코딩, 취약점 점검. Never writes exploits.
---
# Technical security review

Checklist
- Injection: SQL/NoSQL/OS/template — parameterize, never string-build.
- AuthN/AuthZ: every handler checks identity and ownership (IDOR).
- Secrets: none in code, logs, errors, client bundles, test fixtures.
- Input/output: validate at boundary, encode on output (XSS), size limits, file-type checks.
- SSRF, path traversal, unsafe deserialization, CSRF, permissive CORS.
- Crypto: vetted libraries; no MD5/SHA1 for passwords; no custom crypto.
- Dependencies: new packages — maintenance, license, known CVEs (run the ecosystem's audit command).

New feature → 5-line threat model: assets · entry points · trust boundaries · top 3 threats (STRIDE) · mitigations.
Report like `dev-code-review`. Defensive guidance only.
