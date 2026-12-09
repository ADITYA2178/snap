---
type: Coding Convention
title: "[System Name] — Coding Conventions"
description: "Unobvious code-writing conventions an AI coding agent must follow in [System Name]"
resource: "[repo-relative or GitHub blob path to lint/format configs]"
tags: [conventions, coding-standards]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# Coding Conventions: [System Name]

## Purpose

This document captures the **unobvious** conventions, patterns, and rules that an AI coding agent must follow when writing code in this codebase. It is not about architecture (see `../architecture/index.md`) or business rules (see `../prd/index.md`). It is about **how code is written here** — the patterns an agent wouldn't infer from reading a single file.

Focus on what's surprising or non-standard. Don't document universal practices ("use meaningful variable names"). Document the things that would trip up a competent developer who is new to this codebase.

This document is loaded as context for every implementation task.

---

## 1. Code organization rules

<!-- Agent: Extract from linter configs, folder structure conventions,
  and import patterns observed across the codebase.
  What goes where? What are the naming conventions for files?
-->

[TODO]

<!-- Example:

- **One class per file.** File name matches class name in kebab-case (`order-service.ts` → `OrderService`).
- **Domain layer never imports from infrastructure.** Dependencies flow inward: `controller → service → repository → entity`. Never the reverse.
- **No barrel exports (`index.ts`).** Each import must reference the specific file. This is enforced by ESLint.
- **Test files live next to source.** `order-service.ts` and `order-service.spec.ts` are siblings in the same directory, not in a separate `__tests__/` folder.
- **DTOs are always separate files.** Request and response shapes live in `dto/` directories, never inline in controllers.

-->

---

## 2. Naming conventions

<!-- Agent: Extract from linting rules, existing code patterns, 
  and any documentation in the codebase. -->

[TODO]

<!-- Example:

| What | Convention | Example |
|------|-----------|---------|
| Files | kebab-case | `order-service.ts` |
| Classes | PascalCase | `OrderService` |
| Interfaces | PascalCase, no `I` prefix | `OrderRepository` (not `IOrderRepository`) |
| Functions/methods | camelCase | `createOrder()` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| Database columns | snake_case | `customer_id` |
| API paths | kebab-case, plural nouns | `/api/v1/order-items` |
| Events | dot-separated, past tense | `order.placed`, `payment.captured` |
| Environment variables | UPPER_SNAKE_CASE | `DATABASE_URL` |

-->

---

## 3. Language and framework rules

<!-- Agent: Extract from tsconfig, ESLint/Prettier configs, 
  and observed patterns. What does this codebase enforce? -->

[TODO]

<!-- Example (TypeScript/NestJS):

- **Strict TypeScript.** `strict: true` in tsconfig. Never use `any` — use `unknown` and narrow.
- **No `as` type assertions.** Use type guards or generic constraints instead. Enforced by ESLint rule `@typescript-eslint/consistent-type-assertions`.
- **No `let`.** Use `const` everywhere. If a value needs to change, restructure the logic (map/reduce/ternary).
- **No default exports.** All exports are named. Enforced by ESLint.
- **Async/await only.** No `.then()` chains. No callback-style APIs.
- **Dependency injection via constructors.** Never import and instantiate services directly. Use NestJS `@Injectable()` and constructor injection.

-->

---

## 4. Error handling patterns

<!-- Agent: How does this codebase handle errors? Are there custom 
  exception classes? Is there a global error handler? -->

[TODO]

<!-- Example:

- **All business errors extend `BaseBusinessException`.** Never throw raw `Error` or `HttpException` directly.
- **Exception classes live in `exceptions/` directory** within each module.
- **Global exception filter** (`AllExceptionsFilter`) catches all unhandled exceptions and formats them as `{ error: string, message: string, details?: any }`.
- **Never swallow errors silently.** Every `catch` block must either re-throw, log + re-throw, or return an explicit error response.
- **Database errors are wrapped.** Repository methods catch database exceptions and throw domain-specific exceptions (`OrderNotFoundException`, not `EntityNotFoundError`).

-->

---

## 5. Testing conventions

<!-- Agent: What testing patterns does this codebase follow?
  TDD? Test file naming? Mocking strategy? -->

[TODO]

<!-- Example:

- **Test file naming:** `[name].spec.ts` for unit tests, `[name].e2e-spec.ts` for end-to-end.
- **Unit tests mock all external dependencies.** Use `jest.mock()` or NestJS testing module with overrides.
- **Integration tests use testcontainers.** Real PostgreSQL and Redis instances, not mocks.
- **No snapshot tests.** They're brittle and discouraged.
- **Test descriptions use "should" phrasing.** `it('should return 404 when order not found')`.
- **Arrange-Act-Assert structure.** Every test has clearly separated setup, execution, and verification sections.
- **Minimum coverage:** 80% line coverage enforced in CI. Critical paths (payments, auth) require 95%.

-->

---

## 6. API conventions

<!-- Agent: Patterns for how APIs are structured, versioned, 
  and documented in this codebase. -->

[TODO]

<!-- Example:

- **All API routes are versioned:** `/api/v1/...`
- **Controllers are thin.** They validate input (via DTO), call the service, and return the response. No business logic in controllers.
- **Request validation uses `class-validator` decorators** on DTO classes. Controllers use `@UsePipes(ValidationPipe)`.
- **All list endpoints support pagination** via `?page=N&limit=N`. Default: page 1, limit 20, max 100.
- **Responses use consistent envelope:** `{ data: T }` for single items, `{ data: T[], pagination: {...} }` for lists.
- **Soft delete pattern:** Entities are never physically deleted. They have an `archived_at` timestamp. Queries filter by `archived_at IS NULL` by default.

-->

---

## 7. Database and data access patterns

<!-- Agent: ORM usage, migration conventions, query patterns. -->

[TODO]

<!-- Example:

- **TypeORM with repository pattern.** Each entity has a dedicated repository class.
- **Migrations are timestamped and sequential.** Never modify an existing migration. Create a new one.
- **No raw SQL in services.** All queries go through TypeORM query builder or repository methods.
- **Transactions wrap multi-step operations.** Use `@Transaction()` decorator or `queryRunner.startTransaction()`.
- **UUIDv4 for all primary keys.** Generated in application code, not by the database.
- **All timestamps are UTC.** No timezone-aware columns. Timezone conversion happens in the presentation layer.

-->

---

## 8. Patterns and anti-patterns

<!-- Agent: What patterns are encouraged? What patterns are 
  explicitly banned? This is the most valuable section — 
  it captures the tribal knowledge that isn't in any config file. -->

[TODO]

<!-- Example:

### Encouraged patterns

- **Domain events for cross-module communication.** When module A needs to notify module B, publish an event. Never import module B's service into module A.
- **Value objects for domain concepts.** `Money`, `EmailAddress`, `OrderId` — not raw strings or numbers.
- **Guard clauses for early returns.** Validate preconditions at the top of methods and return early, rather than nesting if/else.

### Banned anti-patterns

- **No God services.** If a service class exceeds 300 lines, it needs to be split.
- **No circular dependencies.** If A depends on B and B depends on A, introduce an event or a shared interface.
- **No business logic in entities.** Entities are data containers with validation. Business logic lives in services.
- **No environment-specific code paths.** `if (process.env.NODE_ENV === 'production')` is a code smell. Use configuration objects injected via DI.

-->

---

## 9. Git and workflow conventions

<!-- Agent: Branching strategy, commit message format, PR conventions. -->

[TODO]

<!-- Example:

- **Branch naming:** `feature/TICKET-123-short-description`, `fix/TICKET-456-bug-name`
- **Commit messages:** Conventional commits — `feat:`, `fix:`, `chore:`, `refactor:`, `test:`, `docs:`
- **One logical change per commit.** Squash-merge to main.
- **PRs require 1 approval** from a team member and passing CI.
- **No force-push to main or develop.**

-->
