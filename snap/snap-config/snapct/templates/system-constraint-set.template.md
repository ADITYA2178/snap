---
type: System Constraint Set
title: "[System Name] — System Constraints"
description: "Technical limitations that affect the user experience in [System Name]"
resource: "[repo-relative or GitHub blob path to config/source enforcing these constraints]"
tags: [constraints, prd]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# System Constraints: [System Name]

<!-- 
  Agent: Fill from Sub-agents B + C.
  These are technical limitations that affect the user experience.
  Only include constraints that a user, product manager, or downstream 
  developer would need to know about. Internal infrastructure details 
  that don't affect behavior should be omitted.
-->

[TODO]

<!-- Example format:

| ID | Constraint | Impact | Source | Confidence |
|----|-----------|--------|--------|------------|
| SC-5.1 | Maximum file upload size: 10MB | Users cannot upload files larger than 10MB | `.env: MAX_UPLOAD_SIZE_MB=10` | [VERIFIED] |
| SC-5.2 | Report data refreshes every 24 hours | Dashboard shows data up to 24h old | `jobs/reportSync.ts` (cron: daily) | [VERIFIED] |
| SC-5.3 | Export limited to 5,000 records | Large datasets require multiple exports | `services/ExportService.ts:12` | [NEEDS CONFIRMATION] — Business rule or technical default? |
| SC-5.4 | API rate limit: 100 requests/minute per user | High-frequency integrations may be throttled | `middleware/rateLimit.ts` | [VERIFIED] |

-->
