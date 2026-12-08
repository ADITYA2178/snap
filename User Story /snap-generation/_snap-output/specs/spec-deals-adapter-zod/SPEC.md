---
id: SPEC-deals-adapter-zod
companions:
  - adapter-technical-spec.md
sources: []
rules_touched: []
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# Adapter Pattern + Zod v4 Boundary for the Angular 21 Deals App

## Why

**Pain + mandate.** The bond-issuance Deals app consumes OpenAPI-generated DTOs that use snake_case, ISO date strings, decimals as strings and nullable fields, and these DTOs are used directly in components. Backend changes therefore spread through the UI, and malformed data shows up as `NaN`, crashes or wrong dates. This is a regulated financial workflow (ISIN, LEI, settlement dates), so the UI has to reject or flag data that breaks the contract at the boundary, before anyone sees or acts on it. The Adapter pattern with Zod as the single runtime check decouples the UI from the wire format. Dependency Injection, Repository and a Signal Store appear only where they support the adapter.

## Capabilities

- **CAP-1**
  - **intent:** Every HTTP response body is parsed by a Zod v4 DTO schema before any application code reads it.
  - **success:** Repositories call `get<unknown>`/`put<unknown>` only and pass bodies to an adapter. The lint rule and the review checklist (companion §13) find no unparsed body access.
- **CAP-2**
  - **intent:** Adapters map parsed DTOs to camelCase domain models with `Date`, `number`, non-null defaults and the derived fields `isEditable`, `displayName` and `daysToMaturity`.
  - **success:** Adapter unit tests pass for a valid DTO, a missing optional field, an unknown enum, a malformed date and a bad decimal, with an injected fixed clock.
- **CAP-3**
  - **intent:** The term sheet is bidirectional, and one Zod form schema drives both UI validation and `toApi`.
  - **success:** `fromApi(toApi(x))` deep-equals `x`, and `toApi` output deep-equals the OpenAPI example wire DTO.
- **CAP-4**
  - **intent:** List parsing supports a `fail-fast` or `skip-invalid` policy. Under `skip-invalid`, bad rows are dropped and reported while the remaining rows load.
  - **success:** With 1 bad row out of N, the result has N−1 items plus 1 rejected entry carrying its index. Under `fail-fast` the same input throws `AdapterError`.
- **CAP-5**
  - **intent:** An enum value the UI does not know becomes `UNKNOWN` with a logged warning and never crashes the page.
  - **success:** A term sheet with status `FROZEN` yields `UNKNOWN`, `isEditable = false`, exactly one warning, and `toApi` refuses to serialise it.
- **CAP-6**
  - **intent:** Errors are classified as network, HTTP, contract or business. Each class has a defined message for the user and a log-safe telemetry record. Dev fails loudly; prod degrades and reports.
  - **success:** Repository tests produce `NetworkError` (status 0), `HttpApiError` with `isBusinessRule` (422 + reasonCode), and `AdapterError` carrying the correlationId. Telemetry records contain only endpoint templates, correlationIds and `path:code` pairs.
- **CAP-7**
  - **intent:** Components, stores and facades consume domain models only.
  - **success:** ESLint `no-restricted-imports` blocks `src/app/api`, deep data-layer paths and `zod` outside `features/*/data` and `core`.
- **CAP-8**
  - **intent:** CI fails when the backend OpenAPI document drifts in a way the Zod schemas reject.
  - **success:** The contract suite fails on a mutated example or on a newly required property, and passes on the current spec. It runs on pull requests and daily.
- **CAP-9**
  - **intent:** Existing endpoints migrate to adapters one at a time, without breaking changes.
  - **success:** Each step of the migration plan (companion §12) ships on its own with the app green, starting with a shadow-parse phase that has no user impact.

## Constraints

- Angular 21: standalone components only, `inject()` only, signal `input()`/`output()`, and `@if`/`@for`/`@switch` control flow. No NgModules, no constructor injection, no `*ngIf`/`*ngFor`. Change detection is zoneless.
- `[EXPERIMENTAL]` APIs (`httpResource`, Signal Forms) are marked as such and always ship next to a stable alternative (HttpClient + `map`; Reactive Forms + `zodValidator`).
- TypeScript runs in strict mode with no `any` and no `as` assertions except `as const`. DTO types come from `z.input`/`z.output`/`z.infer` and are never hand-written.
- Zod v4 APIs only: `z.iso.date`/`z.iso.datetime`, `z.strictObject`, `z.looseObject`, the `error` parameter, `z.prettifyError`.
- Adapters are pure. They take no `HttpClient` and no store; the only injected dependency is `CLOCK`, and the exported `map*` functions receive `now` as a parameter.
- Response DTOs use `z.object` (strip), request DTOs and the form schema use `z.strictObject`, and `ApiError` uses `z.looseObject` to accept both `reason_code` and `reasonCode`.
- Logs and telemetry carry endpoint templates (`GET /deals/{id}`), correlationIds, issue paths and codes only. They never carry bodies, issue messages, identifiers, amounts or concrete URLs.
- Adapted strings are never rendered through `innerHTML` or `bypassSecurityTrust*`.
- Cross-field refinements check for valid `Date` values before comparing, because Zod v4 runs object refinements after non-aborting field issues.
- Validation rules: ISIN uses the ISO 6166 Luhn check digit. LEI follows ISO 17442 (18 alphanumerics + 2 digits, MOD 97-10 = 1). Settlement must be on or after trade, and maturity after settlement. Form amounts accept `k/m/mm/b/bn` shorthand. A coupon written with `%` is divided by 100, and a bare coupon must be ≤ 1.
- Deal status is `DRAFT | IN_REVIEW | APPROVED | REJECTED` (+ `UNKNOWN`), and stage is `TERMS | OBLIGATIONS | SETTLEMENT` (+ `UNKNOWN`). Only `DRAFT` is editable.
- Scope is single-tranche with non-split deliveries.

## Non-goals

- Generating Zod schemas automatically from OpenAPI.
- Replacing the generated API client. It may stay, but only inside `features/*/data`.
- Server-side validation or business-rule enforcement, for which the backend remains authoritative.
- Multi-tranche and split-delivery structures, and the prototype's DLT, stakeholder, obligation, allocation and settlement steps.
- Arbitrary-precision decimal arithmetic.

## Success signal

A reviewer can verify that the backend renaming a field, adding a status, or sending one malformed deal row produces three outcomes. CI fails the contract job before merge. A dev build throws with a readable Zod tree. A prod build still renders the other deals, shows "Unknown" or "N deal(s) could not be displayed", and sends one log-safe telemetry event carrying the correlationId. In none of these cases does a component change.

## Assumptions

- Amounts, coupon and price are represented as `number`, assuming amounts stay below 2^53 and exact sub-cent precision is not required.
- Backend DTOs are snake_case, and the generated client lives in `src/app/api`.
- Trade, settlement and maturity dates are ISO dates (`YYYY-MM-DD`) interpreted as UTC midnight, and `updated_at`/`created_at` are ISO date-times with an offset.
- Correlation IDs arrive in the `X-Correlation-Id` response header.
- Business-rule rejections arrive as HTTP 409/422 with a `reasonCode`.

## Open Questions

- Should amounts use a decimal library (big.js or decimal.js) because they can exceed 2^53 or need exact cents?
- Is `IN_REVIEW` editable by reviewers, or only `DRAFT` (the current rule)?
- Which telemetry sink receives contract reports: Sentry, Datadog or OpenTelemetry?
- Where is the authoritative OpenAPI document published for the CI drift job (`DEALS_OPENAPI_URL`)?
