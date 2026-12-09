---
type: Data Model Index
title: "[System Name] — Data Model"
description: "Entity overview, table inventory, ER diagram, and migration coupling analysis for [System Name]"
resource: "[repo-relative or GitHub blob path to schema/migration source]"
tags: [data-model]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ../index.md
---

# Data Model: [System Name]

> **Freshness:** Last full scan [YYYY-MM-DD] (commit `[hash]`).
> Sections most prone to drift: table inventory (updated by every migration), ER diagram (updated on module extraction).
> snap-dev-story appends a stale notice here when a migration-bearing story completes.

## 1. Entity overview

<!-- Agent: List all domain entities with a one-line description and a
  link to its OKF Data Entity concept file. This is the table of contents
  for entities/ — full attribute/constraint/state-transition detail lives
  in each entity's own file, not here. -->

[TODO]

<!-- Example:

| Entity | Table | Owner module | Description | Detail |
|--------|-------|-------------|-------------|--------|
| Order | `orders` | Orders | Customer purchase with line items | [entities/order.md](./entities/order.md) |
| OrderItem | `order_items` | Orders | Individual product in an order | [entities/order-item.md](./entities/order-item.md) |
| User | `users` | Users | Customer or admin account | [entities/user.md](./entities/user.md) |
| Payment | `payments` | Payments | Payment transaction record | [entities/payment.md](./entities/payment.md) |
| Product | `products` | Catalog | Product listing | [entities/product.md](./entities/product.md) |
| Inventory | `inventory` | Inventory | Stock levels per product | [entities/inventory.md](./entities/inventory.md) |

-->

---

## 2. Database table inventory

<!-- Agent: All tables, their owner module, and whether they're 
  shared across modules. Shared tables = coupling points for migration. -->

[TODO]

<!-- Example:

| Table | Owner module | Purpose | Shared? | Coupling risk |
|-------|-------------|---------|---------|---------------|
| orders | Orders | Order records | No | — |
| order_items | Orders | Line items per order | No | — |
| users | Users | User accounts | **Yes** — read by Orders, Payments | High |
| payments | Payments | Payment transactions | No | — |
| products | Catalog | Product listings | **Yes** — read by Orders, Inventory | High |
| inventory | Inventory | Stock levels | **Yes** — read by Orders | Medium |
| addresses | Users | Shipping/billing addresses | **Yes** — read by Orders | Low |
| audit_log | System | Audit trail | **Yes** — written by all modules | Low (append-only) |

**Migration note:** Tables marked "Shared" are accessed by multiple modules. 
These represent coupling points that will need resolution during decomposition
(e.g., replace direct DB access with API calls, or duplicate data with events).

-->

---

## 3. Entity relationship diagram

<!-- Agent: Mermaid ER diagram showing all entities and their relationships. 
  
  If the system has more than ~15 entities, split into domain-specific 
  ER diagrams (e.g., "Order domain ER", "User domain ER") rather than
  one massive diagram.
-->

[TODO]

<!-- Example:

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    ORDERS ||--o| PAYMENTS : "paid via"
    PRODUCTS ||--o{ ORDER_ITEMS : "ordered as"
    PRODUCTS ||--|| INVENTORY : "tracked in"
    USERS ||--o{ ADDRESSES : has
    
    USERS {
        uuid id PK
        string email UK
        string name
        enum role
        timestamp created_at
    }
    
    ORDERS {
        uuid id PK
        uuid customer_id FK
        enum status
        decimal total
        varchar currency
        timestamp created_at
    }
    
    ORDER_ITEMS {
        uuid id PK
        uuid order_id FK
        uuid product_id FK
        int quantity
        decimal unit_price
    }
    
    PAYMENTS {
        uuid id PK
        uuid order_id FK
        string stripe_charge_id
        enum status
        decimal amount
    }
    
    PRODUCTS {
        uuid id PK
        string name
        decimal price
        boolean active
    }
    
    INVENTORY {
        uuid id PK
        uuid product_id FK
        int quantity_available
        int quantity_reserved
    }
```

-->

---

## Appendix: Migration coupling analysis

<!-- Agent: Auto-generated summary of cross-module data dependencies.
  This section is specifically for migration planning.
  Which entities would need to be separated if modules become services? -->

[TODO]

<!-- Example:

| If extracting... | Must resolve access to... | Suggested approach |
|-----------------|--------------------------|-------------------|
| Orders → service | `users` table (customer lookup) | API call to User Service |
| Orders → service | `products` table (price lookup) | Cache product data locally, sync via events |
| Orders → service | `inventory` table (stock check) | API call to Inventory Service |
| Payments → service | `orders` table (order validation) | Receive order data in payment request payload |

-->
