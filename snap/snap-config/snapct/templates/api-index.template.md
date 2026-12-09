---
type: API Index
title: "[System Name] — API"
description: "API endpoint inventory and shared request/response conventions for [System Name]"
resource: "[repo-relative or GitHub blob path to route/controller source]"
tags: [api]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ../index.md
---

# API: [System Name]

## 1. Endpoint inventory

<!-- Agent: Complete table of every API endpoint in the system, grouped by
  module, each linking to its own OKF API Endpoint concept file under
  ./endpoints/. If an OpenAPI spec exists, cross-validate against it. -->

[TODO]

<!-- Example:

### Orders

| # | Method | Path | Auth | Description | Detail |
|---|--------|------|------|-------------|--------|
| 1 | POST | /api/v1/orders | Customer | Create new order from cart | [endpoints/post-orders.md](./endpoints/post-orders.md) |
| 2 | GET | /api/v1/orders | Customer, Admin | List orders (filtered by role) | [endpoints/get-orders.md](./endpoints/get-orders.md) |
| 3 | GET | /api/v1/orders/:id | Customer, Admin | Get order details | [endpoints/get-orders-id.md](./endpoints/get-orders-id.md) |
| 4 | PATCH | /api/v1/orders/:id/cancel | Customer, Admin | Cancel an order | [endpoints/patch-orders-id-cancel.md](./endpoints/patch-orders-id-cancel.md) |

### Payments

| # | Method | Path | Auth | Description | Detail |
|---|--------|------|------|-------------|--------|
| 5 | POST | /api/v1/payments/webhook | Stripe signature | Handle payment webhook | [endpoints/post-payments-webhook.md](./endpoints/post-payments-webhook.md) |

**Summary:** [N] endpoints across [M] modules.

-->

---

## 2. Common request/response patterns

<!-- Agent: Document shared patterns across APIs — error format,
  pagination, filtering, auth header format. This avoids repetition 
  in per-endpoint files. -->

[TODO]

<!-- Example:

### Error response format

All errors follow this structure:

```json
{
  "error": "ERROR_CODE",
  "message": "Human-readable description",
  "details": {}
}
```

| Status | Error code | Meaning |
|--------|-----------|---------|
| 400 | VALIDATION_ERROR | Request body failed validation |
| 401 | UNAUTHORIZED | Missing or invalid auth token |
| 403 | FORBIDDEN | Valid token but insufficient role |
| 404 | NOT_FOUND | Resource does not exist |
| 409 | CONFLICT | Business rule violation (e.g., stock unavailable) |
| 422 | UNPROCESSABLE | Valid request but cannot be completed (e.g., past cancellation window) |
| 429 | RATE_LIMITED | Too many requests |

### Pagination

All list endpoints accept:
- `?page=1&limit=20` (default: page 1, limit 20, max 100)

Response wraps results:

```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 154,
    "pages": 8
  }
}
```

### Authentication header

```
Authorization: Bearer <jwt_access_token>
```

-->
