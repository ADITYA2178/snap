# Example output

This is what a finished guide file should read like. It is from a NestJS + Prisma API.
Use it to calibrate tone and density. Do not copy its content — your repo is different.

---

---
title: "API features"
generated_by: snapct
generated: 2026-10-15
lake_version: "1.2.0"
source_commits:
  "api": "c698687e5d1f4a0b9b7d3e2a1f6c8d90a4b5c6d7"
---

# HOWTO: API features (`apps/api`)

Common changes to the API service. For why the code is organised this way, see `CLAUDE.md`.

All paths below are relative to `apps/api/src/`.

---

## Add a new environment variable

**When you need this:** you're adding a setting that changes between local, staging, and production.

**Steps:**
1. Add your variable to the `envSchema` object in `platform/config/env.schema.ts`.
   Give it a default if the app can start without it. Leave it required if a missing
   value should stop startup — `DATABASE_URL` works that way.
2. For a `true`/`false` flag, use the `booleanFromEnv` helper.
   Plain `z.coerce.boolean()` treats the string `"false"` as true.
3. Add a getter to `platform/config/app-config.service.ts`.
   Feature code reads config through this service, never `process.env`.
4. Add the variable to `apps/api/.env.example`, with a one-line comment. Comment it out
   if it's optional.
5. If `env.schema.spec.ts` asserts the full defaults object, add your key there too.

**Copy this example:** `WEB_APP_URL` — see it in `env.schema.ts`, its `webAppUrl` getter in
`app-config.service.ts`, and its entry in `.env.example`.

**Watch out for:**
- A bad or missing value stops the app at startup with a readable error. That's deliberate.
  Don't work around it with a try/catch in feature code.

---

## Add a validated request body

**When you need this:** your endpoint accepts a POST or PATCH body.

**Steps:**
1. Write a Zod schema for the body.
2. Wrap it in a DTO class: `export class YourDto extends createZodDto(YourSchema) {}`.
3. Type the handler parameter with the DTO class: `@Body() body: YourDto`.
   The global validation pipe only checks parameters typed this way. An untyped
   parameter passes through unchecked.

**Copy this example:** `domain/tenant-manager/tenants/dto/create-tenant.dto.ts`.

**Watch out for:**
- Never use `z.date()` or `z.coerce.date()` in a DTO. Swagger's schema generator throws
  on a `Date` type, and that crashes the whole app at boot — not just that route.
  Use `z.iso.date()` instead, which gives you a `YYYY-MM-DD` string.
- Prisma accepts that date string directly. Convert to a real `Date` only where a service
  needs to do arithmetic on it.
- Validation failures already return a `400` with a `message` array. Don't hand-format
  your own validation error response.

---

## Add a new database model

**Before you start:** decide whether the model is tenant-scoped or platform-level.

- **Tenant-scoped** — it has a `tenantId` and belongs to one organization.
- **Platform-level** — it's staff-only data with no owning tenant, like `AuditEvent`.

**Steps:**
1. Add the model to `prisma/schema.prisma`.
2. Add indexes for whatever you'll filter or sort by.
   `AuditEvent` shows the pattern with its `[tenantId, createdAt]` index.
3. If the model is tenant-scoped, add its name to `TENANT_MODELS` in
   `platform/tenancy/tenant-prisma.ts`.
4. Run `npm run db:migrate`. The migration lands in `prisma/migrations/` and gets committed.
5. In the service that uses the model, inject `TENANT_PRISMA` if it's tenant-scoped, or
   `PrismaService` if it's platform-level.

**Copy this example:** `AuditEvent` in `prisma/schema.prisma` for a platform-level model.
The docblock in `tenant-prisma.ts` explains the tenant-scoped path.

**Watch out for:**
- Injecting `TENANT_PRISMA` in a staff-facing service will fail. Staff users have no
  tenant context, and tenant-scoped queries fail closed by design.
- Better Auth owns the `User`, `Organization`, and `Member` tables. To add a field, use
  `additionalFields` in `auth.factory.ts` and run `npm run auth:generate`. Editing those
  model blocks by hand gets overwritten.

---

## What makes this good

- Every step names one file and does one thing.
- The reason for a step is on its own line, after the instruction.
- The decision comes before the steps, not buried inside step 3.
- Each gotcha starts with what the reader will actually see go wrong.
- Nothing is hedged. "The app crashes at boot", not "this may cause issues".
- No sentence needs a second read.
