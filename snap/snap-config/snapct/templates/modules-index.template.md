---
type: Module Index
title: "[System Name] — Module Index"
description: "Module list, dependency matrix, and migration extraction order for [System Name]"
resource: "[repo-relative or GitHub blob path to the analyzed source tree]"
tags: [modules, migration]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ../index.md
---

# Module Index: [System Name]

## 1. Module list

<!-- Agent: Populated during architecture Step 1 (SA-2 findings).
  List every module/bounded area with a one-line description,
  its primary responsibility, and a link to its deep-dive doc (if exists).
-->

[TODO]

<!-- Example:

| Module | Description | Owner | Deep-dive |
|--------|-------------|-------|-----------|
| orders | Order creation, lifecycle, and fulfillment orchestration | Orders team | [orders.md](./orders.md) |
| payments | Payment authorization, capture, refunds, and webhook handling | Payments team | [payments.md](./payments.md) |
| users | User registration, authentication, and profile management | Platform team | *Not yet documented* |
| inventory | Stock tracking, reservation, and replenishment | Fulfillment team | *Not yet documented* |
| notifications | Email, SMS, and push notification dispatch | Platform team | *Not yet documented* |
| reports | Reporting and data export | Analytics team | *Not yet documented* |

-->

---

## 2. Module-wise process flows

<!-- Agent: One Mermaid diagram per module showing
  the internal flow within that module.
  These are the "zoomed-in" views referenced from ../architecture/index.md.
-->

[TODO]

<!-- Example:

### Orders module

```mermaid
flowchart TD
    A[POST /orders] --> B[Validate cart items]
    B --> C{Stock available?}
    C -->|Yes| D[Calculate totals]
    C -->|No| E[Return 409 Conflict]
    D --> F[Create order record]
    F --> G[Authorize payment]
    G -->|Success| H[Confirm order]
    G -->|Failure| I[Rollback order]
    H --> J[Emit order.placed event]
```

### Payments module

```mermaid
flowchart TD
    A[POST /payments/webhook] --> B[Verify Stripe signature]
    B --> C{Event type?}
    C -->|payment_intent.succeeded| D[Confirm order]
    C -->|payment_intent.failed| E[Mark payment failed]
    D --> F[Emit payment.captured event]
```

-->

---

## 3. Module dependency matrix

<!-- Agent: Fill after all modules are identified.
  Show how each module depends on other modules.
  
  Dependency types:
  - "sync" = direct synchronous call (HTTP, gRPC, function call)
  - "DB read" = reads another module's database tables directly
  - "DB write" = writes to another module's database tables
  - "event pub" = publishes events consumed by the other module
  - "event sub" = consumes events published by the other module
  - "—" = no dependency
  
  Shared database access (DB read/write) represents the tightest 
  coupling and is the hardest to decompose during migration.
-->

[TODO]

<!-- Example:

**Read as:** Row module depends on column module via the listed mechanism.

| ↓ depends on → | Orders | Payments | Users | Inventory | Notifications |
|----------------|--------|----------|-------|-----------|--------------|
| **Orders** | — | sync | DB read | event pub | event pub |
| **Payments** | sync | — | DB read | — | — |
| **Users** | — | — | — | — | — |
| **Inventory** | event sub | — | — | — | — |
| **Notifications** | event sub | — | DB read | — | — |
| **Reports** | DB read | DB read | DB read | DB read | — |

-->

---

## 4. Module dependency diagram

<!-- Agent: Mermaid diagram visualizing the dependency matrix.
  Use solid arrows for sync calls and DB access.
  Use dashed arrows for event-based (async) dependencies.
  Label each arrow with the coupling type.
-->

[TODO]

<!-- Example:

```mermaid
flowchart LR
    Orders -->|sync call| Payments
    Orders -->|DB read| Users
    Payments -->|DB read| Users
    Orders -.->|event: order.placed| Inventory
    Orders -.->|event: order.placed| Notifications
    Notifications -->|DB read| Users
    Reports -->|DB read| Orders
    Reports -->|DB read| Payments
    Reports -->|DB read| Users
    Reports -->|DB read| Inventory
```

-->

---

## 5. Migration extraction order

<!-- Agent: Derived from the dependency matrix above.
  Modules with no inbound dependencies can be extracted first.
  Modules with the most inbound dependencies should be extracted last.
  
  Shared database tables are the critical coupling points — they must 
  be resolved (via API calls, data duplication, or events) before a 
  module can be independently deployed.
-->

[TODO]

<!-- Example:

| Priority | Module | Inbound deps | Blocking coupling | Recommended approach |
|----------|--------|-------------|-------------------|---------------------|
| 1 (extract first) | Notifications | 0 sync, 2 events | None — purely event-driven | Strangler fig: redirect events to new service |
| 2 | Inventory | 0 sync, 1 event | None — purely event-driven | Strangler fig: redirect events |
| 3 | Payments | 1 sync (from Orders) | Orders calls Payments synchronously | Extract Payments API, update Orders to call it |
| 4 | Reports | 0 sync, 0 events | Reads 4 DB tables directly | Must build read APIs or replicate data via events |
| 5 (extract last) | Users | 0 inbound sync | 3 modules read Users DB directly | Extract Users API first; migrate DB reads to API calls |
| 6 (keep in monolith longest) | Orders | 1 inbound sync | Central hub — most connections | Extract after dependencies are resolved |

**Shared tables requiring resolution before extraction:**

| Table | Currently accessed by | Resolution strategy |
|-------|----------------------|-------------------|
| `users` | Orders (read), Payments (read), Notifications (read), Reports (read) | Create Users API; all modules call API instead of direct DB |
| `products` | Orders (read), Inventory (read/write), Reports (read) | Create Catalog API or replicate via events |

-->
