---
type: Data Entity
title: "[Entity Name]"
description: "[One-line description of what this entity represents]"
resource: "[repo-relative or GitHub blob path to the entity/model source file]"
tags: ["[owner-module]", data-model]
timestamp: "[Date]"
snapct:
  status: in-progress
  confidence: "[verified | needs-confirmation | assumed]"
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# Data Entity: [Entity Name]

**Table:** `[table_name]`
**Owner module:** [module name — links to [../../modules/module-name.md](../../modules/module-name.md)]

## Attributes

<!-- Agent: Full attribute list with types, nullability, and description. -->

[TODO]

<!-- Example:

| Attribute | Type | Nullable | Description |
|-----------|------|----------|-------------|
| id | UUID | No | Primary key |
| customer_id | UUID | No | FK → users.id |
| status | enum | No | Order lifecycle state |
| total | decimal(10,2) | No | Calculated order total |
| currency | varchar(3) | No | ISO 4217 currency code |
| shipping_address_id | UUID | Yes | FK → addresses.id |
| notes | text | Yes | Customer notes |
| created_at | timestamp | No | Creation time |
| updated_at | timestamp | No | Last modification |

-->

---

## State transitions

<!-- Agent: Only if this entity has a status/lifecycle field. Omit section otherwise. -->

[TODO]

<!-- Example:

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> pending: Customer submits
    pending --> confirmed: Payment succeeds
    pending --> cancelled: Customer cancels / Payment fails
    confirmed --> shipped: Warehouse dispatches
    shipped --> delivered: Carrier confirms
    confirmed --> cancelled: Admin cancels (within 24h)
```

-->

---

## Indexes

[TODO]

<!-- Example:
- `idx_orders_customer_id` on `customer_id`
- `idx_orders_status` on `status`
- `idx_orders_created_at` on `created_at`
-->

---

## Relationships

<!-- Agent: Links to other Data Entity files this entity relates to, with cardinality. -->

[TODO]

<!-- Example:

| Relationship | Entity | Cardinality |
|-------------|--------|-------------|
| places | [user.md](./user.md) | many orders : 1 user |
| contains | [order-item.md](./order-item.md) | 1 order : many items |
| paid via | [payment.md](./payment.md) | 1 order : 0..1 payment |

-->
