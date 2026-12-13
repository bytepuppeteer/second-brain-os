---
description: Source code rules, applied when editing application code.
paths:
  - "src/**"
  - "**/*.{py,ts,tsx,js,jsx,go,rs,java,kt,cs,rb,php}"
---
- Match the patterns of the neighbouring file before introducing new ones.
- No new dependency without stating why existing ones are insufficient.
- Handle errors explicitly; never swallow exceptions or return fake success.
- Validate input at boundaries; never log secrets or personal data.
