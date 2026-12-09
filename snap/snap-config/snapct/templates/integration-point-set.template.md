---
type: Integration Point Set
title: "[System Name] — Integration Points"
description: "External systems, events, and databases [System Name] depends on"
resource: "[repo-relative or GitHub blob path to integration source]"
tags: [integrations, prd]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# Integration Points: [System Name]

<!-- 
  Agent: Fill from Sub-agent C results.
  External systems the application depends on.
  Include: what data flows in/out, failure modes, and any SLAs or 
  timeouts configured in code.
-->

## External services

[TODO]

<!-- Example:

| Service | Purpose | Data flow | Timeout/Retry | Source | Confidence |
|---------|---------|-----------|---------------|--------|------------|
| Stripe | Payment processing | Sends: amount, currency, card token. Receives: charge ID, status | 30s timeout, 3 retries | `services/PaymentService.ts` | [VERIFIED] |
| SendGrid | Transactional email | Sends: recipient, template ID, variables | 10s timeout, no retry | `services/EmailService.ts` | [VERIFIED] |
| S3 | File storage | Uploads: user files, report exports | No timeout configured | `services/StorageService.ts` | [NEEDS CONFIRMATION] |

-->

## Events published

[TODO]

<!-- Example:

| Event name | Publisher | Payload summary | Consumers | Confidence |
|------------|----------|----------------|-----------|------------|
| `order.placed` | OrderService | `{orderId, customerId, total, items[]}` | InventoryService, NotificationService | [VERIFIED] |
| `payment.completed` | PaymentService | `{orderId, chargeId, amount}` | OrderService | [NEEDS CONFIRMATION] — Consumer list may be incomplete |

-->

## Events consumed

[TODO]

<!-- Example:

| Event name | Consumer | Action taken | Source | Confidence |
|------------|----------|-------------|--------|------------|
| `inventory.reserved` | OrderService | Updates order status to "ready_to_ship" | `handlers/inventoryReserved.ts` | [VERIFIED] |

-->

## Databases

[TODO]

<!-- Example:

| Store | Type | Key entities | Accessed by | Confidence |
|-------|------|-------------|-------------|------------|
| `orders` (PostgreSQL) | RDBMS | orders, order_items, order_history | OrderService, ReportService | [VERIFIED] |
| `sessions` (Redis) | Cache | user sessions, rate limit counters | AuthMiddleware | [ASSUMED] |

-->
