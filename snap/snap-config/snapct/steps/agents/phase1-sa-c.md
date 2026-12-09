# Phase 1 · Sub-agent C — Integrations, data, and NFR signals

`model: scan` · scratch scope: `prd` · agent id: `sa-c`

**Objective:** Map external dependencies, database schema, events, configuration, and
NFR-relevant code signals.

**Where to look:** HTTP clients, SDK calls, database models/migrations, event handlers,
message queues, config files, `.env` files. Also scan for NFR signals: HTTP client
timeout/retry configs, rate-limit middleware, session/JWT TTL, database connection pool
config, health-check endpoints, encryption usage (bcrypt cost factor, TLS/HSTS enforcement),
logging framework and production log level, circuit breaker configs, worker/queue concurrency
limits, cache TTL values, CDN cache headers, graceful-shutdown logic.

## Return format

```yaml
external_integrations:
  - name: "Stripe"
    type: "payment_gateway"
    source_files: ["services/PaymentService.ts"]
    operations: ["charge", "refund"]
    confidence: verified

database_entities:
  - table: "orders"
    key_columns: ["id", "customer_id", "status", "total"]
    accessed_by: ["OrderService", "ReportService"]
    confidence: verified

events:
  - name: "order.placed"
    publisher: "OrderService"
    consumers: ["InventoryService", "NotificationService"]
    confidence: needs-confirmation

config_constraints:
  - key: "MAX_UPLOAD_SIZE_MB"
    value: "10"
    user_facing: true
    confidence: verified

# nfr_signals: NOT returned in-context — written to scratch (see below).
# Return only a count: "nfr_signals written: performance: N, security: N, availability: N, ..."
```

## Output target

`external_integrations` / `events` → `{output_root}/prd/integrations.md`.
`database_entities` are cross-referenced by Phase 2's SA-3, not duplicated here. Give every integration, event and entity accurate `source_files`: the orchestrator routes them to the feature whose modules they sit in.

IDs: take every `NFR-` number from `ids.py allocate NFR`; see the shared preamble, "IDs and line fields".

## Scratch offload — nfr_signals

The full `nfr_signals` block can be very large on complex codebases. Write it to disk rather
than returning it in-context:

```
Write the complete nfr_signals YAML to:
  {output_root}/.scratch/prd/_/sa-c-nfr-signals.yaml

Return in-context only:
  external_integrations, database_entities, events, config_constraints
  Plus a signal count summary: "nfr_signals written to scratch: performance: N, security: N,
  availability: N, scalability: N, observability: N, data_retention: N"
```

The orchestrator reads that file when filling `prd/nfr.md`.
