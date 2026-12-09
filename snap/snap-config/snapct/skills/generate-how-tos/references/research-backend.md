# Research brief — backend

You are gathering facts so someone else can write step-by-step guides. Work through the
areas below **in order**. Area 1 is mandatory; it tells you which later areas apply.

## How to answer each area

For each area write this block into your findings file:

```markdown
### A4 — Auth & authorization
Present: yes
Pattern: JWT via Better Auth, validated by a global Nest guard.
Key files:
- src/platform/auth/auth.guard.ts:22 — the global guard
- src/platform/auth/roles.decorator.ts:8 — @Roles()
Best example: src/domain/tenants/tenants.controller.ts:31 — a role-gated endpoint
To add one: decorate the handler with @Roles([...]), add the role to the Role enum
Commands: none
Traps: staff users have no activeOrganizationId, so TENANT_PRISMA fails for them
```

If the area doesn't exist: `### A4 — Auth & authorization` / `Present: no` and nothing else.

Rules:
- Read the code. Never answer from how the framework normally works.
- "To add one" is the payload. Trace what a real past change touched — use `git log`
  on a recent feature if history is available.
- "Best example" must be the cleanest current instance, not the oldest one.
- Copy command names verbatim from `package.json` / `Makefile` / gradle.

---

## A1 — Orientation (always do this)

- Language, framework, and exact version. Cite the manifest line.
- Deployable units. Cross-check `docker-compose.yml`, `k8s/`, Helm charts, Procfile.
- Entrypoint file. Trace the real boot order: config load → DB connect → middleware →
  listen. Name each step's file.
- How modules/routes get registered. Is there a central place a new feature must be
  added to? **This is the single most important thing for guide writing.**
- Dependency injection: framework-native, a DI library, or manual wiring.
- Folder convention. Is it layered (`controllers/`, `services/`), feature-based, or
  domain-driven? Is there a split like `platform/` vs `domain/`, `core/` vs `features/`?
  If so, what decides which side new code goes on?
- Any scaffolding generator (`plop`, `nest g`, `rails g`, a `create-*.sh`).
- Internal starter-kit / wrapper package every service inherits from.

**Decides:** whether later areas run once or per service. Record the answer plainly.

## A2 — Config & secrets

- Where env vars are declared and validated. Is there a schema (Zod, Joi, Pydantic,
  `@ConfigurationProperties`)? Does startup fail on a missing value?
- The typed accessor feature code is supposed to use, instead of reading `process.env`
  or `os.environ` directly.
- `.env.example` or equivalent — does adding a var require updating it?
- Secrets: `.env`, Vault, cloud Secrets Manager, K8s Secrets, SOPS.
- Feature flags: which system, where a flag is defined, how it's read in code.
- Config precedence when defaults, files, env vars, and flags can all set one value.

**Feeds:** "Add a new environment variable", "Add a feature flag".

## A3 — Data layer

- Database(s) and driver. ORM / query builder / raw SQL.
- Where the schema lives (`schema.prisma`, `models.py`, entity classes, `.sql` files).
- Migration tool and the **exact commands** for: create a migration, apply locally,
  apply in deploy. Are migrations committed?
- How a new model gets wired to the code that uses it (repository, DAO, generated client,
  a `db:generate` step).
- Indexing convention on new models.
- Soft delete vs hard delete. A `deleted_at` convention that new models must follow.
- Seed/fixture script and its command.
- Caching layer, what's cached, how it's invalidated.

**Feeds:** "Add a new model/table", "Write a migration", "Add a cached read".

## A4 — Auth & authorization

- AuthN mechanism: session cookie, JWT, OAuth2/OIDC, API keys, mTLS. Where minted.
- Where a request is authenticated: gateway, middleware, guard, decorator.
- AuthZ model: roles, permissions, policies, ACL rows, or scattered checks.
- **Where the role/permission list is defined** — the enum, constant, or table a new one
  must be added to. Name every file that must change to add one.
- How an endpoint gets gated. The exact decorator/middleware/annotation, with an example.
- Public/unauthenticated route escape hatch (`@Public()`, a route allowlist).
- How the current user reaches handler code (`req.user`, a context object, DI).

**Feeds:** "Add a role", "Add a permission", "Protect an endpoint", "Make a route public".

## A5 — API surface

- Style: REST, GraphQL, gRPC, tRPC. Versioning scheme.
- How a route is declared, and whether it must be registered anywhere else.
- Request validation: which library, where schemas live, how they attach to a handler.
- Response shape convention. Is there a serializer, DTO, or envelope?
- Error responses: the global handler, the standard error shape, the exception classes
  feature code should throw.
- Pagination convention: cursor or offset, and the shared helper if there is one.
- OpenAPI/spec generation — is it generated from code, and does adding a route need
  extra annotations?
- Inter-service calls: protocol, client, discovery, timeouts, retries, circuit breakers.

**Feeds:** "Add an endpoint", "Validate a request body", "Return a paginated list",
"Call another service".

## A6 — Background jobs & scheduling

*Skip entirely if there is no queue, scheduler, or worker.*

- Queue/scheduler: BullMQ, Celery, Sidekiq, SQS consumers, cron, K8s CronJob, Temporal.
- Where job definitions live, and where a new job must be registered.
- How a job is enqueued from request code.
- Retry, backoff, and dead-letter configuration.
- Idempotency convention — how existing jobs avoid double side effects.
- Multi-replica safety: locking or leader election so cron fires once.
- How to run a job manually in dev.

**Feeds:** "Add a background job", "Enqueue work from a request", "Run a job locally".

## A7 — Integrations & webhooks

*Skip if there are no third-party calls.*

- Inventory of outbound integrations with the client/adapter file for each.
- Is there an adapter layer, or are SDKs called from business logic directly?
- Credential handling per integration; sandbox vs production separation.
- Inbound webhooks: where the receiver lives, how the signature is verified, replay
  protection, and where a new webhook route must be registered.
- Timeout/retry/fallback behaviour on an outbound call.

**Feeds:** "Add a third-party integration", "Receive a webhook".

## A8 — Notifications

*Skip if nothing is sent to users.*

- Email/SMS/push provider and the sending service or helper.
- Where templates live and how a new one is added.
- Whether sending is synchronous or queued.
- Opt-out / preference checks that a new notification must respect.

**Feeds:** "Send a new email/notification".

## A9 — Multi-tenancy

*Skip if single-tenant.*

- Model: database per tenant, schema per tenant, or shared tables with a tenant column.
- How scoping is enforced: middleware, RLS, a wrapped client, or per-query filters.
- What a new tenant-scoped model must do to be scoped correctly. Be exact.
- How the current tenant reaches query code.
- Which data is deliberately **not** tenant-scoped, and how that's expressed.

**Feeds:** "Add a tenant-scoped model", "Query across tenants safely".

## A10 — File storage

*Skip if no uploads.*

- Backend: S3/GCS/Azure/local. The client wrapper.
- Upload flow: presigned URL or proxied through the app.
- Size/type validation, and where it's enforced.
- Access control on reads: public bucket, signed URL, auth-gated proxy.
- Key/path naming convention for new files.
- Cleanup when the owning record is deleted.

**Feeds:** "Upload a file", "Serve a private file".

## A11 — Search

*Skip if there's no search engine.*

- Engine, index definitions, and how a document maps to a record.
- How the index stays in sync: dual write, CDC, or a reindex job.
- Reindex command.

**Feeds:** "Make a model searchable".

## A12 — Workflows, state & time

- Domain entities with a real lifecycle. Is the state machine explicit or implied by
  status strings? Where are transitions enforced?
- What a new status/transition requires touching.
- Timestamp convention: UTC everywhere or mixed. Where conversion happens.
- Date/time library in use — and whether more than one is in use.

**Feeds:** "Add a status to a workflow", "Handle dates correctly".

## A13 — Observability & audit

- Logger, format, and how to get a logger in a new service/class.
- Correlation/request ID propagation.
- Metrics, tracing, error tracking — and what a new feature must do to appear in them.
- Audit logging for sensitive actions: where events are written, and how to add an
  event type.
- Health checks, and how to add a dependency indicator.

**Feeds:** "Log correctly", "Add an audit event", "Add a health check".

## A14 — Testing

- Frameworks per level: unit, integration, e2e. Config file for each.
- File naming and location convention for each level.
- How dependencies are mocked. Is there a shared factory, a builder convention, or
  hand-rolled mocks per test?
- Test data: fixtures, factories, seeded DB.
- What e2e tests need running first (a test database, its command, its port).
- The exact commands: run all, run one file, run with coverage.
- Coverage gate, if any.

**Feeds:** "Write a unit test", "Write an integration/e2e test", "Mock a dependency".

## A15 — Local dev, CI & shipping

- Getting it running from a clean clone: exact command sequence.
- Dependencies that must be up (docker compose services, ports).
- Seed data command.
- Hot reload / watch command.
- CI pipeline: the steps that block a merge (lint, typecheck, test, build).
- Pre-commit hooks and what they check.
- Deploy target and rollout mechanism. Migration ordering relative to deploy.
- Rollback procedure.

**Feeds:** "Run it locally", "Get CI to pass", "Ship a change safely".

## A16 — Conventions & code quality

- Linter, formatter, and their commands. Which are enforced in CI.
- Language strictness settings (TS `strict`, mypy, nullability).
- Naming conventions visible in code: files, classes, exports.
- Import rules: path aliases, forbidden cross-layer imports, an enforced boundary.
- Commit convention and branch model, if enforced by config.

**Feeds:** every guide's "Watch out for" bullets, and "Getting started".

---

## Also run

The backend section of `grep-signals.md`. Report only hits that change what a guide
should tell someone to do.
