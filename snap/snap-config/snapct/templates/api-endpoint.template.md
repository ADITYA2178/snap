---
type: API Endpoint
title: "[METHOD] [/path]"
description: "[One-line description of what this endpoint does]"
resource: "[repo-relative or GitHub blob path to the controller/route source file]"
tags: ["[owner-module]", api]
timestamp: "[Date]"
snapct:
  status: in-progress
  confidence: "[verified | needs-confirmation | assumed]"
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# [METHOD] [/path]

**Owner module:** [module name — links to [../../modules/module-name.md](../../modules/module-name.md)]
**Auth:** [None | Required (role) | Signature-verified webhook]

## Description

[TODO]

## Request body

<!-- Omit this section for GET/DELETE endpoints without a body. -->

```json
{
  "field": "type"
}
```

## Success response

```json
{
  "status": "[HTTP status]",
  "body": {}
}
```

## Error responses

| Status | Condition | Body |
|--------|-----------|------|
| [400] | [Invalid input] | `{ "error": "..." }` |

## Sequence diagram

<!-- Agent: Mermaid sequence diagram showing the full call chain
  including external services and database operations. Required for
  endpoints considered critical (payments, auth, checkout, data mutation);
  optional for simple CRUD reads. -->

[TODO]

## Business rules applied

<!-- Link to the rules this endpoint enforces by ID, on the feature page that owns the
  endpoint (../../features/{slug}.md, section 5 or 6) — e.g. BR-112. -->

[TODO]
