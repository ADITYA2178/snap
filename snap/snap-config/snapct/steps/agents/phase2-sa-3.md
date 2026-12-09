# Phase 2 · SA-3 — Data and entities

`model: scan` · scratch scope: `architecture` · agent id: `sa-3`

> Runs under **both** use cases. For `rewrite`, the schema you extract is the parity target for
> the new system's data model.

**Objective:** Map the database schema, entity relationships, and data flow patterns.

**Where to look:** Start with the `stack_hints.schema` and `stack_hints.migrations` values in
your dispatch, plus the entity pattern implied by the framework (`*.entity.ts` for NestJS,
`app/models/*.rb` for Rails, `models.py` for Django, `*Entity.java` for Spring Boot,
`app/Models/*.php` for Laravel, `*.EntityFrameworkCore/` for .NET). Fallback: ORM
models/entities, migration files, database schemas, repository classes.

Schema dumps are often among the largest files in a repo — read their structure (table and
column declarations) before deciding whether any body is needed.

**Fills:** `data-model/index.md` (table inventory, ER diagram, migration-coupling appendix) +
`data-model/entities/{slug}.md` — one file per entity.

## Return format

```yaml
entities:
  - name: "Order"
    table: "orders"
    key_fields: ["id", "customer_id", "status", "total", "created_at"]
    relationships:
      - type: "has_many"
        target: "OrderItem"
      - type: "belongs_to"
        target: "Customer"
    status_values: ["draft", "pending", "confirmed", "shipped", "delivered", "cancelled"]

design_patterns:
  - pattern: "Repository"
    usage: "Data access abstraction for all entities"
    examples: ["OrderRepository", "UserRepository"]
  - pattern: "Observer/Event"
    usage: "Domain events for cross-module communication"
    examples: ["OrderPlacedEvent → InventoryListener"]
```

## Output target

`design_patterns` goes to `architecture/patterns.md` (`type: Design Pattern Set`), not into
individual entity files.
