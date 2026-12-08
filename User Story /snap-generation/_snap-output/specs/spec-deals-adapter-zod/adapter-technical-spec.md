# Adapter Pattern + Zod v4 at the API Boundary — Angular 21 Deals App

> Technical companion to `SPEC.md` (spec `deals-adapter-zod`). Every TypeScript block below was compiled with `ngc` (Angular 21.2, TypeScript 5.9, `strict`, `strictTemplates`, `noUncheckedIndexedAccess`, `noImplicitOverride`) against Zod 4.6 and `@ngrx/signals` 21.1, and every test block passes under Vitest. Domain: single-tranche, non-split bond issuance.

---

## 1. Overview & Goals

### 1.1 Problem the Adapter solves

| Force | Without an adapter | With an adapter |
|---|---|---|
| Shape mismatch | Components read `deal.issuer_name`, `new Date(dto.trade_date)`, `Number(dto.amount)` inline, in every template | One mapping per entity: camelCase, `Date`, `number`, non-null defaults, derived fields |
| Untrusted data | A string where a number was promised renders `NaN`; a missing field crashes a template at runtime | The body is `unknown` until a Zod schema parses it; violations become a typed `AdapterError` at the boundary |
| Backend coupling | A renamed field ripples through stores, components and tests | A rename touches one schema and one mapper; the domain model, and everything above it, is unchanged |

### 1.2 Goals

- Every HTTP response body is parsed by a Zod schema before any application code reads it.
- Components, stores and facades see **domain models only**: no DTO, no schema, no `HttpErrorResponse`.
- Contract breaks are caught three times: CI (OpenAPI drift test), dev runtime (fail-fast, loud), prod runtime (degrade, report).
- The term-sheet form and the request DTO share one schema, so UI validation and the wire contract cannot diverge.

### 1.3 Non-goals

- Generating Zod schemas from OpenAPI automatically. Schemas are hand-authored and drift-tested; generation may come later.
- Replacing the OpenAPI-generated client. It may still issue requests, but its types stay inside the data layer.
- Server-side validation or business rules. The backend remains authoritative; client checks only improve UX.
- Multi-tranche and split-delivery deals.
- An arbitrary-precision decimal type. Amounts are `number` within the safe-integer range; see SPEC open questions.

### 1.4 Why Zod at the boundary

- **Parse, don't validate.** `schema.safeParse(unknown)` either returns a typed, *transformed* value (strings → `Date`/`number`) or a structured error. There is no "validated but still a string" middle state.
- **One schema = type + runtime check.** `z.input<typeof S>` is the wire DTO, `z.output<typeof S>` the parsed DTO. A hand-written interface can drift from what is checked at runtime; an inferred one cannot.
- **Standard Schema.** Zod 4 implements Standard Schema, so Angular Signal Forms consume the same schema with no bridge.

### 1.5 Supporting patterns — and why each is here

| Pattern | Exists only to… |
|---|---|
| **Dependency Injection** (`@Injectable({ providedIn: 'root' })`, `InjectionToken`) | make adapters swappable in tests and give them an injected `CLOCK`, so derived fields stay deterministic |
| **Repository** | be the *single* place an adapter meets an HTTP response, so "every response is parsed" is checkable in one file per feature |
| **Signal Store** (`@ngrx/signals`) | expose adapted domain models as signals (`deals`, `selectedDeal`, `loading`, `error`) and keep components ignorant of transport and validation |

---

## 2. Architecture

### 2.1 Read path

```mermaid
%% docs/diagrams/read-path.mmd
flowchart LR
  A[HttpClient / generated API service] -->|body: unknown| B[Zod DTO schema<br/>safeParse]
  B -->|z.output: Date, number| C[Adapter.map<br/>DTO → Domain]
  B -->|ZodError| E[AdapterError<br/>issues + endpoint + correlationId]
  C --> D[Repository<br/>applies list policy]
  D --> F[Signal Store / Facade<br/>deals · selectedDeal · loading · error]
  F --> G[Component<br/>domain models only]
  E --> D
```

### 2.2 Write path

```mermaid
%% docs/diagrams/write-path.mmd
flowchart LR
  A[Form value<br/>strings] --> B[TermsheetFormSchema<br/>normalise + cross-field rules]
  B -->|TermsheetDraft| C[TermsheetAdapter.toApi<br/>Domain → Request DTO]
  C -->|parse with strictObject| D[Repository PUT]
  D --> E[API]
  E -->|response: unknown| F[TermsheetAdapter.fromApi]
```

### 2.3 Error path

```mermaid
%% docs/diagrams/error-path.mmd
flowchart TD
  H[HttpErrorResponse] -->|status 0| N[NetworkError]
  H -->|status ≥ 400| I[apiErrorInterceptor<br/>ApiErrorAdapter.fromApiOrFallback]
  I --> X[HttpApiError<br/>isBusinessRule = 409/422 + reasonCode]
  P[ZodError in adapter] --> AE[AdapterError]
  N --> S[Store: toUiError → error signal]
  X --> S
  AE --> S
  AE --> R[ContractReporter<br/>paths + codes only]
  S --> T[Component renders UiError / toast]
  U[Unhandled] --> G[AppErrorHandler<br/>dev: prettifyError + rethrow<br/>prod: report]
```

### 2.4 Layer responsibilities

| Layer | MAY | MUST NOT |
|---|---|---|
| Generated API client (`src/app/api`) | Build URLs and requests | Be imported outside `features/*/data` |
| Zod schema | Check types and formats, normalise case and whitespace, convert strings to `Date`/`number`, run cross-field refinements | Rename keys to camelCase, compute derived fields, call DI or IO |
| Adapter | Rename, default, derive (`isEditable`, `displayName`, `daysToMaturity`), serialise (`toApi`) | Inject `HttpClient`, read stores, log payloads, mutate input |
| Repository | Call HTTP, tag endpoint templates, apply adapters and the list policy, report skipped rows | Return DTOs; catch errors in order to hide them |
| Interceptor | Convert `HttpErrorResponse` into `NetworkError` or `HttpApiError` | Swallow errors; parse success bodies |
| Store / Facade | Hold domain models and a `UiError`; orchestrate calls | Import `zod`, schemas, adapters, or `HttpErrorResponse` |
| Component | Render domain models; build a `TermsheetDraft` from the form schema | Import from `src/app/api`; call `safeParse` on HTTP data; use `innerHTML` with adapted strings |

### 2.5 Where errors are raised

1. **Schema**: `safeParse` fails, and the adapter wraps the `ZodError` in an `AdapterError` together with the endpoint template and correlationId.
2. **List**: under `skip-invalid`, each failed row becomes a `RejectedItem`. The repository reports it, and the store shows a non-blocking notice.
3. **HTTP**: the interceptor raises a `NetworkError` (status 0) or an `HttpApiError` (any other status). An error body that is not a valid ApiError gets a fallback, so error handling itself never throws.
4. **Store**: `toUiError(e)` turns all of the above into a single render-safe `UiError`.
5. **Unhandled**: `AppErrorHandler`. In dev it prints `z.prettifyError` and rethrows; in prod it reports and keeps the app running.

---

## 3. Folder & File Structure

```text
# src/app (tree)
src/app/
├── api/                                  # OpenAPI-generated client — imported ONLY from features/*/data
├── core/
│   ├── adapters/
│   │   ├── adapter.ts                    # Adapter<TDto,TDomain,TRequest>, ZodAdapter, ListPolicy, ListResult
│   │   ├── adapter-error.ts              # AdapterError
│   │   ├── adapter-config.ts             # ADAPTER_CONFIG, CLOCK, provideAdapters()
│   │   ├── contract-warnings.ts          # unknown-enum warning sink
│   │   ├── identifiers.ts                # isValidIsin, isValidLei (pure)
│   │   ├── page.ts                       # PaginatedSchema<T>, adaptPage
│   │   ├── zod-primitives.ts             # isoDate, decimalString, nullableWithDefault, enumWithFallback, …
│   │   └── index.ts
│   ├── errors/                           # NetworkError, HttpApiError, UiError, ContractReporter, AppErrorHandler
│   ├── forms/zod-validator.ts            # Reactive Forms bridge
│   └── http/                             # ApiError schema+adapter, interceptor, ENDPOINT context token
├── features/deals/
│   ├── data/
│   │   ├── models/      deal.model.ts, termsheet.model.ts, index.ts
│   │   ├── schemas/     deal.schema.ts, termsheet.schema.ts, termsheet-form.schema.ts, index.ts
│   │   ├── adapters/    deal-summary.adapter.ts, deal.adapter.ts, termsheet.adapter.ts, index.ts
│   │   ├── deals.repository.ts
│   │   └── index.ts                      # PUBLIC surface of the feature's data layer
│   ├── state/deals.store.ts
│   └── ui/              deals-page.component.ts, deal-list.component.ts, termsheet-form.component.ts
├── app.config.ts
└── app.routes.ts
src/testing/fixtures/deals.fixtures.ts
contract/deals-api.contract.spec.ts
openapi/deals-api.json                    # fetched from the backend in CI
```

### 3.1 Naming conventions

| Artifact | File | Symbol |
|---|---|---|
| DTO schema | `<entity>.schema.ts` | `<Entity>DtoSchema`, `<Entity>RequestDtoSchema` |
| DTO types | same file | `<Entity>Dto` = `z.output`, `<Entity>WireDto` = `z.input` |
| Form schema | `<entity>-form.schema.ts` | `<Entity>FormSchema`, `<Entity>FormValue`, `<Entity>FormOutput` |
| Domain model | `<entity>.model.ts` | `<Entity>` (no suffix), `<Entity>Draft` for what users submit |
| Adapter | `<entity>.adapter.ts` | `<Entity>Adapter` class + exported pure `map<Entity>()` |
| Endpoint template | repository constant | `'GET /deals/{id}'` (verb + path template, never a concrete URL) |

### 3.2 Barrel rules

- `features/<x>/data/index.ts` is the **only** import path into the data layer from outside it. It exports models, the repository and the form schema, and nothing else. DTO schemas and adapters stay internal.
- Barrels never re-export from `src/app/api`.
- `core/adapters/index.ts` is consumed only by data layers and `core/*`.

The barrel shown below is the feature's whole public surface. ESLint enforces the boundary underneath it.

```ts
// src/app/features/deals/data/index.ts
// Public surface of the data layer: domain models, the repository, and the form schema.
// Schemas for DTOs and the adapters are internal; ESLint blocks deep imports from outside data/.
export * from './models';
export { DealsRepository, API_BASE_URL, type DealListQuery } from './deals.repository';
export {
  TermsheetFormSchema,
  emptyTermsheetForm,
  type TermsheetFormOutput,
  type TermsheetFormValue,
} from './schemas/termsheet-form.schema';
```

```js
// eslint.config.js
import tseslint from 'typescript-eslint';

export default tseslint.config({
  files: ['src/app/**/*.ts'],
  ignores: ['src/app/core/**', 'src/app/features/*/data/**', '**/*.spec.ts'],
  rules: {
    'no-restricted-imports': ['error', {
      patterns: [
        { group: ['**/api', '**/api/**'], message: 'Generated DTOs stay in features/*/data. Import domain models from the data barrel.' },
        { group: ['**/data/adapters/**', '**/data/schemas/**', '**/data/models/**'], message: 'Import from features/<x>/data (the barrel) only.' },
        { group: ['zod'], message: 'Validation lives in schemas; UI code consumes domain models.' },
      ],
    }],
    // `as const` stays allowed; `x as Deal` after a parse does not.
    '@typescript-eslint/consistent-type-assertions': ['error', { assertionStyle: 'never' }],
  },
});
```

---

## 4. Core Contracts

### 4.1 `Adapter` contract and `ZodAdapter` base

`fromApi` takes `unknown` because nothing about an HTTP body is trustworthy. The context argument carries the endpoint template and the correlationId, so that each error identifies where it came from. `ZodAdapter` implements parse, error wrapping and list policy once, which leaves a concrete adapter as a schema plus a pure `map` function.

```ts
// src/app/core/adapters/adapter.ts
import { z } from 'zod';
import { AdapterError } from './adapter-error';

export type ListPolicy = 'fail-fast' | 'skip-invalid';

/** Where the payload came from. `endpoint` is a template such as `GET /deals/{id}`. */
export interface AdapterContext {
  readonly endpoint: string;
  readonly correlationId?: string | null;
}

export interface RejectedItem {
  readonly index: number;
  readonly error: AdapterError;
}

export interface ListResult<T> {
  readonly items: readonly T[];
  readonly rejected: readonly RejectedItem[];
}

/**
 * The one contract every adapter honours. `fromApi` accepts `unknown` on purpose:
 * the HTTP body is untrusted until a schema has parsed it.
 */
export interface Adapter<TDto, TDomain, TRequest = never> {
  fromApi(dto: unknown, ctx: AdapterContext): TDomain;
  fromApiList(dtos: unknown, ctx: AdapterContext, policy: ListPolicy): ListResult<TDomain>;
  toApi?(domain: TDomain): TRequest;
  /** Pure DTO → domain mapping on already-parsed data. Exposed for unit tests. */
  map(dto: TDto): TDomain;
}

const unknownArray = z.array(z.unknown());

/** Implements parse + error wrapping + list policy once; concrete adapters only write `map` (and `toApi`). */
export abstract class ZodAdapter<TSchema extends z.ZodType, TDomain, TRequest = never>
  implements Adapter<z.output<TSchema>, TDomain, TRequest>
{
  protected abstract readonly schema: TSchema;
  protected abstract readonly entity: string;

  abstract map(dto: z.output<TSchema>): TDomain;

  fromApi(dto: unknown, ctx: AdapterContext): TDomain {
    const result = this.schema.safeParse(dto);
    if (!result.success) throw this.error(result.error, ctx);
    return this.map(result.data);
  }

  fromApiList(dtos: unknown, ctx: AdapterContext, policy: ListPolicy): ListResult<TDomain> {
    const list = unknownArray.safeParse(dtos);
    if (!list.success) throw this.error(list.error, ctx);

    const items: TDomain[] = [];
    const rejected: RejectedItem[] = [];
    list.data.forEach((raw, index) => {
      const parsed = this.schema.safeParse(raw);
      if (parsed.success) {
        items.push(this.map(parsed.data));
        return;
      }
      const error = this.error(parsed.error, ctx);
      if (policy === 'fail-fast') throw error;
      rejected.push({ index, error });
    });
    return { items, rejected };
  }

  private error(zodError: z.ZodError, ctx: AdapterContext): AdapterError {
    return new AdapterError({ endpoint: ctx.endpoint, entity: this.entity, zodError, correlationId: ctx.correlationId ?? null });
  }
}
```

### 4.2 `AdapterError`

This error has two audiences. Developers need the whole Zod tree, so it holds `zodError`. Telemetry may only receive log-safe data, so `toLogRecord()` emits issue paths and codes only, never issue messages (which could echo input) and never payloads.

```ts
// src/app/core/adapters/adapter-error.ts
import { z } from 'zod';

export interface AdapterErrorInit {
  readonly endpoint: string;
  readonly entity: string;
  readonly zodError: z.ZodError;
  readonly correlationId: string | null;
}

/**
 * A response broke its contract. Carries Zod issues for diagnostics, the endpoint *template*
 * (never a concrete URL), and the backend correlationId for cross-system tracing.
 */
export class AdapterError extends Error {
  override readonly name = 'AdapterError';
  readonly endpoint: string;
  readonly entity: string;
  readonly correlationId: string | null;
  readonly zodError: z.ZodError;

  constructor(init: AdapterErrorInit) {
    super(`Contract violation: ${init.entity} from ${init.endpoint} (${init.zodError.issues.length} issue(s))`);
    this.endpoint = init.endpoint;
    this.entity = init.entity;
    this.correlationId = init.correlationId;
    this.zodError = init.zodError;
  }

  get issues(): readonly z.core.$ZodIssue[] {
    return this.zodError.issues;
  }

  /** Log-safe summary: paths and issue codes only — no messages that might echo input, no payload. */
  toLogRecord(): Readonly<Record<string, string | number | null | readonly string[]>> {
    return {
      type: 'contract',
      entity: this.entity,
      endpoint: this.endpoint,
      correlationId: this.correlationId,
      issueCount: this.issues.length,
      issues: this.issues.map((i) => `${i.path.map(String).join('.') || '<root>'}:${i.code}`),
    };
  }
}
```

### 4.3 Reusable Zod primitives

These are the boundary vocabulary that every schema is built from. The rules come from the reference prototype's BDT normalisation: ISIN Luhn check, LEI, `k/m/mm/b/bn` amount shorthand, coupon `%` converted to a decimal, and date ordering. LEI validation is stricter than the prototype's: it also checks the ISO 7064 MOD 97-10 checksum.

```ts
// src/app/core/adapters/identifiers.ts
/** Converts A–Z to 10–35 and keeps digits, as ISIN (ISO 6166) and LEI (ISO 17442) both require. */
function expandAlnum(value: string): string {
  let out = '';
  for (const ch of value) {
    out += /\d/.test(ch) ? ch : String(ch.charCodeAt(0) - 55);
  }
  return out;
}

/** ISO 6166: 2-letter country, 9 alphanumerics, 1 Luhn check digit over the expanded string. */
export function isValidIsin(value: string): boolean {
  if (!/^[A-Z]{2}[A-Z0-9]{9}\d$/.test(value)) return false;
  const digits = expandAlnum(value.slice(0, 11));
  let sum = 0;
  let double = true;
  for (let i = digits.length - 1; i >= 0; i--) {
    let n = Number(digits[i]);
    if (double) {
      n *= 2;
      if (n > 9) n -= 9;
    }
    sum += n;
    double = !double;
  }
  return (10 - (sum % 10)) % 10 === Number(value[11]);
}

/** ISO 17442: 18 alphanumerics + 2 check digits; ISO 7064 MOD 97-10 over the expanded string must equal 1. */
export function isValidLei(value: string): boolean {
  if (!/^[A-Z0-9]{18}\d{2}$/.test(value)) return false;
  const digits = expandAlnum(value);
  let remainder = 0;
  for (const ch of digits) {
    remainder = (remainder * 10 + Number(ch)) % 97;
  }
  return remainder === 1;
}
```

```ts
// src/app/core/adapters/zod-primitives.ts
import { z } from 'zod';
import { reportContractWarning } from './contract-warnings';
import { isValidIsin, isValidLei } from './identifiers';

const MS_PER_DAY = 86_400_000;

/** Wire `YYYY-MM-DD` → `Date` at UTC midnight, so the calendar day never shifts with the user's timezone. */
export const isoDate = z.iso.date({ error: 'Expected an ISO date (YYYY-MM-DD)' }).transform((s) => new Date(`${s}T00:00:00.000Z`));

/** Wire ISO-8601 timestamp with offset (e.g. `2026-09-29T10:15:00Z`) → `Date`. */
export const isoDateTime = z.iso.datetime({ offset: true, error: 'Expected an ISO date-time with offset' }).transform((s) => new Date(s));

/** Plain decimal string (no exponent, no thousands separators) → finite number within the safe-integer range. */
export const decimalString = z
  .string()
  .trim()
  .regex(/^-?\d+(\.\d+)?$/, { error: 'Expected a decimal string, e.g. "500000000" or "0.03875"' })
  .transform(Number)
  .refine((n) => Number.isFinite(n) && Math.abs(n) <= Number.MAX_SAFE_INTEGER, {
    error: 'Decimal is outside the safely representable range',
  });

/** `null` / `undefined` on the wire → a non-null domain default. */
export function nullableWithDefault<T extends z.ZodType>(schema: T, fallback: z.output<T>) {
  return schema.nullish().transform((v): z.output<T> => v ?? fallback);
}

/**
 * Known enum literal passes through; any other string becomes `'UNKNOWN'` and emits a contract warning.
 * A backend that adds a status must never crash the UI.
 */
export function enumWithFallback<const T extends readonly [string, ...string[]]>(values: T, field: string) {
  const known: ReadonlySet<string> = new Set(values);
  const isKnown = (v: string): v is T[number] => known.has(v);
  return z.string().transform((v): T[number] | 'UNKNOWN' => {
    if (isKnown(v)) return v;
    reportContractWarning({ kind: 'unknown-enum', field, value: v.slice(0, 64) });
    return 'UNKNOWN';
  });
}

/** ISIN (ISO 6166) with Luhn check digit; trims and upper-cases first so `xs1234567896` is accepted. */
export const isinCode = z
  .string()
  .trim()
  .toUpperCase()
  .refine(isValidIsin, { error: 'Invalid ISIN format or check digit' });

/** LEI (ISO 17442): 18 alphanumerics + 2 digits, MOD 97-10 checksum. */
export const leiCode = z
  .string()
  .trim()
  .toUpperCase()
  .refine(isValidLei, { error: 'Invalid LEI (expected 20 characters with valid check digits)' });

// ---------- Form-input primitives (human-typed strings, used only by form schemas) ----------

const MULTIPLIER: Readonly<Record<string, number>> = { k: 1e3, m: 1e6, mm: 1e6, b: 1e9, bn: 1e9 };

/** Market shorthand amount: `500m`, `100k`, `1.5bn`, `250000000` → integer number. */
export const marketAmount = z
  .string()
  .trim()
  .regex(/^\d+(\.\d+)?\s*(k|mm|m|bn|b)?$/i, { error: 'Enter a number; k/m/mm/b/bn shorthand is supported' })
  .transform((s) => {
    const match = /^(\d+(?:\.\d+)?)\s*(k|mm|m|bn|b)?$/i.exec(s);
    const base = Number(match?.[1] ?? Number.NaN);
    const unit = match?.[2]?.toLowerCase();
    return Math.round(base * (unit ? (MULTIPLIER[unit] ?? 1) : 1));
  })
  .refine((n) => Number.isSafeInteger(n) && n > 0, { error: 'Amount must be a positive whole number' });

/** Coupon: `3.875%` → 0.03875; bare `0.03875` kept as a fraction; empty → null. Fractions above 1 (100 %) are rejected. */
export const couponInput = z
  .string()
  .trim()
  .regex(/^(\d+(\.\d+)?\s*%?)?$/, { error: 'Enter a rate such as 3.875% or 0.03875' })
  .transform((s): number | null => {
    if (s === '') return null;
    return s.endsWith('%') ? Number((Number(s.slice(0, -1).trim()) / 100).toPrecision(12)) : Number(s);
  })
  .refine((n) => n === null || (n >= 0 && n <= 1), { error: 'Rate must be between 0% and 100%' });

/** Price as % of par: `99.9` or `99.9%` → 99.9. */
export const priceInput = z
  .string()
  .trim()
  .regex(/^\d+(\.\d+)?\s*%?$/, { error: 'Enter a decimal price as % of par, e.g. 99.9' })
  .transform((s) => Number(s.replace('%', '').trim()))
  .refine((n) => n > 0 && n <= 200, { error: 'Price must be between 0 and 200 % of par' });

// ---------- Shared cross-field rule (DTO schema and form schema both call it) ----------

/**
 * Typed `unknown` on purpose: Zod v4 still runs an object's refinement after NON-aborting field issues
 * (e.g. `invalid_format` on a date), so a field may hold the raw string here, not a Date.
 */
export interface DateTriple {
  readonly trade: unknown;
  readonly settlement: unknown;
  readonly maturity: unknown;
}

export interface DateTriplePaths {
  readonly settlement: string;
  readonly maturity: string;
}

const isValidDate = (v: unknown): v is Date => v instanceof Date && !Number.isNaN(v.getTime());

/** settlement ≥ trade and maturity > settlement. Issues are attached to the later date's path. */
export function checkDateOrder(dates: DateTriple, paths: DateTriplePaths, ctx: z.RefinementCtx): void {
  // A field-level issue has already been reported; comparing would be meaningless (or throw).
  if (!isValidDate(dates.trade) || !isValidDate(dates.settlement) || !isValidDate(dates.maturity)) return;
  if (dates.settlement.getTime() < dates.trade.getTime()) {
    ctx.addIssue({ code: 'custom', message: 'Settlement date must be on or after trade date', path: [paths.settlement] });
  }
  if (dates.maturity.getTime() <= dates.settlement.getTime()) {
    ctx.addIssue({ code: 'custom', message: 'Maturity date must be after settlement date', path: [paths.maturity] });
  }
}

/** Whole days from `now` (UTC midnight) to `date`; negative once matured. */
export function daysBetweenUtc(now: Date, date: Date): number {
  const start = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
  return Math.round((date.getTime() - start) / MS_PER_DAY);
}

/** Domain number → wire decimal string. Refuses exponent notation, which the backend cannot parse. */
export function toDecimalString(n: number): string {
  const s = String(n);
  if (/e/i.test(s)) throw new RangeError(`Cannot serialise ${s} as a plain decimal`);
  return s;
}

/** Domain Date (UTC midnight) → wire `YYYY-MM-DD`. */
export function toIsoDate(d: Date): string {
  return d.toISOString().slice(0, 10);
}
```

### 4.4 Contract warnings (non-fatal)

Zod schemas are module-level constants, outside DI. When `enumWithFallback` meets an unknown value, it reports through a sink. At bootstrap, `provideAdapters()` points that sink at the DI-managed `ContractReporter`, and tests replace the sink with a spy.

```ts
// src/app/core/adapters/contract-warnings.ts
/**
 * Non-fatal contract deviations (e.g. an enum value the UI does not know yet).
 * Carries field names and enum literals only — never free text or payloads.
 */
export interface ContractWarning {
  readonly kind: 'unknown-enum';
  readonly field: string;
  readonly value: string;
}

export type ContractWarningSink = (warning: ContractWarning) => void;

const consoleSink: ContractWarningSink = (w) => console.warn('[contract]', w.kind, w.field, w.value);

let sink: ContractWarningSink = consoleSink;

/** Called once at bootstrap (see provideAdapters) and by tests to capture warnings. */
export function setContractWarningSink(next: ContractWarningSink): void {
  sink = next;
}

export function resetContractWarningSink(): void {
  sink = consoleSink;
}

export function reportContractWarning(warning: ContractWarning): void {
  sink(warning);
}
```

### 4.5 DI registration

Adapters are `@Injectable({ providedIn: 'root' })` classes, so `TestBed` can replace them. `ADAPTER_CONFIG` chooses the list policy by environment, and `CLOCK` makes `daysToMaturity` testable.

```ts
// src/app/core/adapters/adapter-config.ts
import {
  EnvironmentProviders,
  InjectionToken,
  inject,
  isDevMode,
  makeEnvironmentProviders,
  provideEnvironmentInitializer,
} from '@angular/core';
import type { ListPolicy } from './adapter';
import { ContractReporter } from '../errors/contract-reporter';
import { setContractWarningSink } from './contract-warnings';

export interface AdapterConfig {
  /** Dev: one bad row fails the whole list loudly. Prod: bad rows are skipped and reported. */
  readonly listPolicy: ListPolicy;
}

export const ADAPTER_CONFIG = new InjectionToken<AdapterConfig>('ADAPTER_CONFIG', {
  providedIn: 'root',
  factory: () => ({ listPolicy: isDevMode() ? 'fail-fast' : 'skip-invalid' }),
});

/** Injected "now". Makes derived fields such as `daysToMaturity` deterministic in tests. */
export interface Clock {
  now(): Date;
}

export const CLOCK = new InjectionToken<Clock>('CLOCK', {
  providedIn: 'root',
  factory: () => ({ now: () => new Date() }),
});

/** Routes unknown-enum warnings from module-level Zod schemas into the DI-managed reporter. */
export function provideAdapters(config?: Partial<AdapterConfig>): EnvironmentProviders {
  return makeEnvironmentProviders([
    ...(config?.listPolicy
      ? [{ provide: ADAPTER_CONFIG, useValue: { listPolicy: config.listPolicy } satisfies AdapterConfig }]
      : []),
    provideEnvironmentInitializer(() => {
      const reporter = inject(ContractReporter);
      setContractWarningSink((w) => reporter.warn(w));
    }),
  ]);
}
```

```ts
// src/app/core/adapters/index.ts
export * from './adapter';
export * from './adapter-config';
export * from './adapter-error';
export * from './contract-warnings';
export * from './identifiers';
export * from './page';
export * from './zod-primitives';
```

---

## 5. Zod Schemas

### 5.1 Domain models (the target shape)

The adapters produce these models. They are declared first because the schemas reuse the enum tuples (`DEAL_STATUSES`, `DEAL_STAGES`), which keeps a single list of known values.

```ts
// src/app/features/deals/data/models/deal.model.ts
import type { Termsheet } from './termsheet.model';

export const DEAL_STATUSES = ['DRAFT', 'IN_REVIEW', 'APPROVED', 'REJECTED'] as const;
export type KnownDealStatus = (typeof DEAL_STATUSES)[number];
export type DealStatus = KnownDealStatus | 'UNKNOWN';

export const DEAL_STAGES = ['TERMS', 'OBLIGATIONS', 'SETTLEMENT'] as const;
export type DealStage = (typeof DEAL_STAGES)[number] | 'UNKNOWN';

/** What the deal calendar renders. Every field is non-null; absence is expressed as a default. */
export interface DealSummary {
  readonly id: string;
  readonly code: string;
  readonly issuerName: string;
  readonly governingLaw: string;
  readonly stage: DealStage;
  readonly status: DealStatus;
  readonly updatedAt: Date;
  /** Derived: `Acme Corporation · Deal 51X5RT`, or `Deal HONOJQ` when the issuer is not yet known. */
  readonly displayName: string;
  /** Derived: only DRAFT deals accept edits. */
  readonly isEditable: boolean;
}

export interface Deal extends DealSummary {
  readonly createdAt: Date;
  readonly termsheet: Termsheet;
}
```

```ts
// src/app/features/deals/data/models/termsheet.model.ts
import type { DealStatus, KnownDealStatus } from './deal.model';

/** What a user can submit. Produced by the term-sheet form schema; consumed by `TermsheetAdapter.toApi`. */
export interface TermsheetDraft {
  readonly isin: string;
  readonly issuerLei: string;
  /** Expected tranche issuance amount, in currency units. */
  readonly amount: number;
  readonly denomination: number;
  /** % of par, e.g. 99.9 */
  readonly price: number;
  /** Fraction, e.g. 0.03875 for 3.875 %. `null` = floating / not yet set. */
  readonly coupon: number | null;
  readonly tradeDate: Date;
  readonly settlementDate: Date;
  readonly maturityDate: Date;
  readonly status: KnownDealStatus;
}

/** What the API returns, plus derived fields. `status` may be UNKNOWN when the backend adds a value. */
export interface Termsheet extends Omit<TermsheetDraft, 'status'> {
  readonly status: DealStatus;
  readonly isEditable: boolean;
  /** Whole days from today (UTC) to maturity; negative once matured. */
  readonly daysToMaturity: number;
}
```

### 5.2 Term sheet DTO, with the request DTO alongside it

The response schema parses and converts types. The request schema is a `strictObject` that `toApi` runs on its own output, so a typo in the serialiser fails in a unit test instead of at the backend.

```ts
// src/app/features/deals/data/schemas/termsheet.schema.ts
import { z } from 'zod';
import {
  checkDateOrder,
  decimalString,
  enumWithFallback,
  isinCode,
  isoDate,
  leiCode,
} from '../../../../core/adapters';
import { DEAL_STATUSES } from '../models/deal.model';

/** Response shape. `z.object` strips unknown keys, so additive backend fields never reach the app. */
export const TermsheetDtoSchema = z
  .object({
    isin: isinCode,
    issuer_lei: leiCode,
    amount: decimalString,
    denomination: decimalString,
    price: decimalString,
    coupon: decimalString.nullable(),
    trade_date: isoDate,
    settlement_date: isoDate,
    maturity_date: isoDate,
    status: enumWithFallback(DEAL_STATUSES, 'Termsheet.status'),
  })
  .superRefine((dto, ctx) => {
    checkDateOrder(
      { trade: dto.trade_date, settlement: dto.settlement_date, maturity: dto.maturity_date },
      { settlement: 'settlement_date', maturity: 'maturity_date' },
      ctx,
    );
  });

/** Parsed DTO: dates are `Date`, decimals are `number`, keys still snake_case. */
export type TermsheetDto = z.output<typeof TermsheetDtoSchema>;
/** Raw wire DTO, as the backend sends it. */
export type TermsheetWireDto = z.input<typeof TermsheetDtoSchema>;

/**
 * Request shape. `z.strictObject` rejects any key we did not mean to send,
 * catching typos in `toApi` before they reach the backend.
 */
export const TermsheetRequestDtoSchema = z.strictObject({
  isin: z.string().length(12),
  issuer_lei: z.string().length(20),
  amount: z.string(),
  denomination: z.string(),
  price: z.string(),
  coupon: z.string().nullable(),
  trade_date: z.iso.date(),
  settlement_date: z.iso.date(),
  maturity_date: z.iso.date(),
  status: z.enum(DEAL_STATUSES),
});

export type TermsheetRequestDto = z.infer<typeof TermsheetRequestDtoSchema>;
```

### 5.3 Deal summary and deal detail

```ts
// src/app/features/deals/data/schemas/deal.schema.ts
import { z } from 'zod';
import { enumWithFallback, isoDateTime, nullableWithDefault } from '../../../../core/adapters';
import { DEAL_STAGES, DEAL_STATUSES } from '../models/deal.model';
import { TermsheetDtoSchema } from './termsheet.schema';

/** List row. Kept minimal: list parsing cost scales with rows × fields. */
export const DealSummaryDtoSchema = z.object({
  deal_id: z.string().min(1).max(64),
  deal_code: z.string().min(1).max(32),
  issuer_name: nullableWithDefault(z.string().max(200), ''),
  governing_law: nullableWithDefault(z.string().max(100), ''),
  stage: enumWithFallback(DEAL_STAGES, 'Deal.stage'),
  status: enumWithFallback(DEAL_STATUSES, 'Deal.status'),
  updated_at: isoDateTime,
});

export type DealSummaryDto = z.output<typeof DealSummaryDtoSchema>;

/** Detail = summary + term sheet. `.extend` is safe here because DealSummaryDtoSchema has no refinements. */
export const DealDtoSchema = DealSummaryDtoSchema.extend({
  created_at: isoDateTime,
  termsheet: TermsheetDtoSchema,
});

export type DealDto = z.output<typeof DealDtoSchema>;
```

### 5.4 `PaginatedSchema<T>` factory and envelope adapter

`PaginatedSchema(item)` validates an entire page in one pass. Contract tests use it, and so does any caller that wants fail-fast. `adaptPage` parses only the envelope and hands the items to the item adapter, which applies the list policy row by row.

```ts
// src/app/core/adapters/page.ts
import { z } from 'zod';
import type { Adapter, AdapterContext, ListPolicy, RejectedItem } from './adapter';
import { AdapterError } from './adapter-error';

/**
 * Strict generic page schema — used by contract tests and fail-fast parsing.
 * `paginated(DealSummaryDtoSchema)` validates envelope and every item in one pass.
 */
export function PaginatedSchema<T extends z.ZodType>(item: T) {
  return z.object({
    items: z.array(item),
    page: z.int().nonnegative(),
    page_size: z.int().positive(),
    total_items: z.int().nonnegative(),
  });
}

/** Envelope-only schema: items stay `unknown` so the item adapter can apply the list policy per row. */
const PageEnvelopeSchema = PaginatedSchema(z.unknown());

export interface Page<T> {
  readonly items: readonly T[];
  readonly page: number;
  readonly pageSize: number;
  readonly totalItems: number;
  readonly rejected: readonly RejectedItem[];
}

export function adaptPage<TDto, TDomain>(
  raw: unknown,
  itemAdapter: Adapter<TDto, TDomain, unknown>,
  ctx: AdapterContext,
  policy: ListPolicy,
): Page<TDomain> {
  const envelope = PageEnvelopeSchema.safeParse(raw);
  if (!envelope.success) {
    throw new AdapterError({ endpoint: ctx.endpoint, entity: 'Page', zodError: envelope.error, correlationId: ctx.correlationId ?? null });
  }
  const { items, rejected } = itemAdapter.fromApiList(envelope.data.items, ctx, policy);
  return {
    items,
    rejected,
    page: envelope.data.page,
    pageSize: envelope.data.page_size,
    totalItems: envelope.data.total_items,
  };
}
```

### 5.5 `ApiError` DTO

```ts
// src/app/core/http/api-error.schema.ts
import { z } from 'zod';

/**
 * `z.looseObject`: gateways and services add their own diagnostic keys and are inconsistent
 * about casing (`reason_code` vs `reasonCode`). We accept both, then the adapter coalesces.
 */
export const ApiErrorDtoSchema = z.looseObject({
  code: z.string().min(1).max(100),
  message: z.string().max(500),
  reason_code: z.string().max(100).nullish(),
  reasonCode: z.string().max(100).nullish(),
  correlation_id: z.string().max(100).nullish(),
  correlationId: z.string().max(100).nullish(),
});

export type ApiErrorDto = z.output<typeof ApiErrorDtoSchema>;
```

### 5.6 Why DTO types come from `z.infer` / `z.output`

A hand-written `interface DealDto` is a claim about the data, while the schema is the check that is actually run. If the two diverge, TypeScript reports success on code that crashes at runtime. Deriving `DealDto` from `z.output<typeof DealDtoSchema>` makes the type the exact result of the check, and `z.input<…>` is what crosses the wire.

### 5.7 Strict vs strip vs loose

| Constructor | Unknown keys | Use for | Why |
|---|---|---|---|
| `z.object` (strip) | removed | **Response DTOs** | Additive backend changes do not break the UI, and unknown keys never reach app code |
| `z.strictObject` | rejected | **Request DTOs, form schema** | We control this data, so an extra key is a bug on our side |
| `z.looseObject` | kept | **`ApiError`**, OpenAPI document slices | Gateways add diagnostic keys and mix casings; we pick out what we need |

### 5.8 Cross-field refinements

`checkDateOrder` enforces settlement ≥ trade and maturity > settlement in **both** the DTO schema (snake_case paths) and the form schema (camelCase paths), and attaches each issue to the later date. ISIN and LEI checksums are field-level `refine` checks inside `isinCode` and `leiCode`.

> **Zod v4 pitfall (caught by this spec's own tests):** an object's `superRefine` still runs after *non-aborting* field issues such as `invalid_format`, so a date field may still hold the raw string. Cross-field rules must check `instanceof Date` before comparing. That is why `DateTriple` is typed `unknown`. `superRefine` still works in v4; `.check()` is the newer equivalent.

---

## 6. Adapters

### 6.1 Purity: why an adapter has no `HttpClient`

An adapter that fetches can no longer be tested with a plain fixture, cannot be reused for cached or WebSocket data, and hides IO inside what looks like a mapping. Adapters therefore receive data and return data. The only injected dependency is `CLOCK`, and even that is passed to the exported pure `map*` functions as a parameter.

### 6.2 `DealSummaryAdapter`

```ts
// src/app/features/deals/data/adapters/deal-summary.adapter.ts
import { Injectable } from '@angular/core';
import { ZodAdapter } from '../../../../core/adapters';
import type { DealStatus, DealSummary } from '../models';
import { DealSummaryDtoSchema, type DealSummaryDto } from '../schemas';

export const isEditableStatus = (status: DealStatus): boolean => status === 'DRAFT';

export const dealDisplayName = (code: string, issuerName: string): string =>
  issuerName ? `${issuerName} · Deal ${code}` : `Deal ${code}`;

/** Pure mapping, exported separately so DealAdapter reuses it instead of duplicating field logic. */
export function mapDealSummary(dto: DealSummaryDto): DealSummary {
  return {
    id: dto.deal_id,
    code: dto.deal_code,
    issuerName: dto.issuer_name,
    governingLaw: dto.governing_law,
    stage: dto.stage,
    status: dto.status,
    updatedAt: dto.updated_at,
    displayName: dealDisplayName(dto.deal_code, dto.issuer_name),
    isEditable: isEditableStatus(dto.status),
  };
}

@Injectable({ providedIn: 'root' })
export class DealSummaryAdapter extends ZodAdapter<typeof DealSummaryDtoSchema, DealSummary> {
  protected override readonly schema = DealSummaryDtoSchema;
  protected override readonly entity = 'DealSummary';

  override map(dto: DealSummaryDto): DealSummary {
    return mapDealSummary(dto);
  }
}
```

### 6.3 `TermsheetAdapter` (bidirectional)

`toApi` turns UTC-midnight `Date` values back into `YYYY-MM-DD` and numbers into plain decimal strings, refusing exponent notation. Because both directions use one convention, `fromApi(toApi(x))` deep-equals `x`.

```ts
// src/app/features/deals/data/adapters/termsheet.adapter.ts
import { Injectable, inject } from '@angular/core';
import {
  CLOCK,
  ZodAdapter,
  daysBetweenUtc,
  toDecimalString,
  toIsoDate,
} from '../../../../core/adapters';
import type { Termsheet, TermsheetDraft } from '../models';
import {
  TermsheetDtoSchema,
  TermsheetRequestDtoSchema,
  type TermsheetDto,
  type TermsheetRequestDto,
} from '../schemas';
import { isEditableStatus } from './deal-summary.adapter';

/** Pure mapping; `now` is a parameter so the function stays deterministic. */
export function mapTermsheet(dto: TermsheetDto, now: Date): Termsheet {
  return {
    isin: dto.isin,
    issuerLei: dto.issuer_lei,
    amount: dto.amount,
    denomination: dto.denomination,
    price: dto.price,
    coupon: dto.coupon,
    tradeDate: dto.trade_date,
    settlementDate: dto.settlement_date,
    maturityDate: dto.maturity_date,
    status: dto.status,
    isEditable: isEditableStatus(dto.status),
    daysToMaturity: daysBetweenUtc(now, dto.maturity_date),
  };
}

@Injectable({ providedIn: 'root' })
export class TermsheetAdapter extends ZodAdapter<typeof TermsheetDtoSchema, Termsheet, TermsheetRequestDto> {
  protected override readonly schema = TermsheetDtoSchema;
  protected override readonly entity = 'Termsheet';
  private readonly clock = inject(CLOCK);

  override map(dto: TermsheetDto): Termsheet {
    return mapTermsheet(dto, this.clock.now());
  }

  /** Domain → request DTO. Accepts a draft or a loaded term sheet; refuses UNKNOWN status. */
  toApi(domain: TermsheetDraft | Termsheet): TermsheetRequestDto {
    const { status } = domain;
    if (status === 'UNKNOWN') {
      throw new RangeError('A term sheet with UNKNOWN status cannot be submitted');
    }
    // Parse our own output: proves the request matches the strict contract (catches drift in this method).
    return TermsheetRequestDtoSchema.parse({
      isin: domain.isin,
      issuer_lei: domain.issuerLei,
      amount: toDecimalString(domain.amount),
      denomination: toDecimalString(domain.denomination),
      price: toDecimalString(domain.price),
      coupon: domain.coupon === null ? null : toDecimalString(domain.coupon),
      trade_date: toIsoDate(domain.tradeDate),
      settlement_date: toIsoDate(domain.settlementDate),
      maturity_date: toIsoDate(domain.maturityDate),
      status,
    });
  }
}
```

### 6.4 `DealAdapter` (composition)

```ts
// src/app/features/deals/data/adapters/deal.adapter.ts
import { Injectable, inject } from '@angular/core';
import { CLOCK, ZodAdapter } from '../../../../core/adapters';
import type { Deal } from '../models';
import { DealDtoSchema, type DealDto } from '../schemas';
import { mapDealSummary } from './deal-summary.adapter';
import { mapTermsheet } from './termsheet.adapter';

/** Composes the summary and term-sheet mappers; no field logic is duplicated here. */
@Injectable({ providedIn: 'root' })
export class DealAdapter extends ZodAdapter<typeof DealDtoSchema, Deal> {
  protected override readonly schema = DealDtoSchema;
  protected override readonly entity = 'Deal';
  private readonly clock = inject(CLOCK);

  override map(dto: DealDto): Deal {
    return {
      ...mapDealSummary(dto),
      createdAt: dto.created_at,
      termsheet: mapTermsheet(dto.termsheet, this.clock.now()),
    };
  }
}
```

### 6.5 `ApiErrorAdapter`

```ts
// src/app/core/http/api-error.adapter.ts
import { Injectable } from '@angular/core';
import { ZodAdapter, type AdapterContext } from '../adapters';
import { ApiErrorDtoSchema, type ApiErrorDto } from './api-error.schema';

export interface ApiError {
  readonly code: string;
  readonly message: string;
  readonly reasonCode: string | null;
  readonly correlationId: string | null;
}

@Injectable({ providedIn: 'root' })
export class ApiErrorAdapter extends ZodAdapter<typeof ApiErrorDtoSchema, ApiError> {
  protected override readonly schema = ApiErrorDtoSchema;
  protected override readonly entity = 'ApiError';

  override map(dto: ApiErrorDto): ApiError {
    return {
      code: dto.code,
      message: dto.message,
      reasonCode: dto.reason_code ?? dto.reasonCode ?? null,
      correlationId: dto.correlation_id ?? dto.correlationId ?? null,
    };
  }

  /**
   * Error bodies are the least trustworthy payloads (HTML from a proxy, empty 502s).
   * Never throw while handling an error: fall back to a generic ApiError.
   */
  fromApiOrFallback(body: unknown, ctx: AdapterContext): ApiError {
    const parsed = this.schema.safeParse(body);
    if (parsed.success) return this.map(parsed.data);
    return {
      code: 'UNPARSEABLE_ERROR_BODY',
      message: 'The server returned an unexpected error response.',
      reasonCode: null,
      correlationId: ctx.correlationId ?? null,
    };
  }
}
```

```ts
// src/app/features/deals/data/adapters/index.ts
export * from './deal-summary.adapter';
export * from './deal.adapter';
export * from './termsheet.adapter';
```

### 6.6 Derived fields

| Field | On | Rule |
|---|---|---|
| `displayName` | `DealSummary`, `Deal` | `"<issuer> · Deal <code>"`, or `"Deal <code>"` when the issuer is empty |
| `isEditable` | `DealSummary`, `Termsheet` | `status === 'DRAFT'` (`UNKNOWN` is never editable) |
| `daysToMaturity` | `Termsheet` | Whole UTC days from `CLOCK.now()` to `maturityDate`; negative once matured |

### 6.7 Partial or invalid lists

| Policy | Behaviour | Default in |
|---|---|---|
| `fail-fast` | The first invalid row throws an `AdapterError`, and the whole list fails | dev (`isDevMode()`) |
| `skip-invalid` | Invalid rows are dropped and returned as `rejected[]` with index and error; valid rows load | prod |

The repository sends `rejected[]` to `ContractReporter.rejectedItems` (count plus up to 5 log-safe samples). The store exposes `skippedCount`, and the page shows "N deal(s) could not be displayed".

---

## 7. Integration with Angular 21

### 7.1 Endpoint tagging

Every request carries its endpoint *template* in `HttpContext`. The interceptor and the adapters log that template, so deal IDs and query strings never reach telemetry.

```ts
// src/app/core/http/endpoint-context.ts
import { HttpContext, HttpContextToken } from '@angular/common/http';

/** Endpoint *template* (`GET /deals/{id}`), so logs never contain concrete ids or query strings. */
export const ENDPOINT = new HttpContextToken<string>(() => 'UNTAGGED');

export const CORRELATION_HEADER = 'X-Correlation-Id';

export const endpoint = (template: string): HttpContext => new HttpContext().set(ENDPOINT, template);
```

### 7.2 Repository: RxJS `map`, plus an `httpResource()` variant

`observe: 'response'` gives the adapter access to the `X-Correlation-Id` header. `httpResource` is **[EXPERIMENTAL]** (`@experimental 19.2` in the 21.2 typings). Its `parse` option receives the body only, so the correlationId is not available there. The stable path is `get(id)` with the store or `toSignal()`.

```ts
// src/app/features/deals/data/deals.repository.ts
import { HttpClient, HttpParams, httpResource, type HttpResourceRef, type HttpResponse } from '@angular/common/http';
import { Injectable, InjectionToken, inject, type Signal } from '@angular/core';
import { map, type Observable } from 'rxjs';
import { ADAPTER_CONFIG, adaptPage, type AdapterContext, type Page } from '../../../core/adapters';
import { ContractReporter } from '../../../core/errors/contract-reporter';
import { CORRELATION_HEADER, endpoint } from '../../../core/http/endpoint-context';
import { DealAdapter, DealSummaryAdapter, TermsheetAdapter } from './adapters';
import type { Deal, DealStatus, DealSummary, Termsheet, TermsheetDraft } from './models';

export const API_BASE_URL = new InjectionToken<string>('API_BASE_URL', { providedIn: 'root', factory: () => '/api' });

export interface DealListQuery {
  readonly page: number;
  readonly pageSize: number;
  readonly status?: Exclude<DealStatus, 'UNKNOWN'>;
}

const EP = {
  list: 'GET /deals',
  detail: 'GET /deals/{id}',
  saveTermsheet: 'PUT /deals/{id}/termsheet',
} as const;

const ctxOf = (template: string, res: HttpResponse<unknown>): AdapterContext => ({
  endpoint: template,
  correlationId: res.headers.get(CORRELATION_HEADER),
});

/**
 * The ONLY place an adapter is applied to an HTTP response. Everything it returns is a domain model.
 * If you use the OpenAPI-generated service instead of HttpClient, call it here and pass its body to
 * the adapter as `unknown` — never let its generated type leak out of this file.
 */
@Injectable({ providedIn: 'root' })
export class DealsRepository {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE_URL);
  private readonly config = inject(ADAPTER_CONFIG);
  private readonly reporter = inject(ContractReporter);
  private readonly summaryAdapter = inject(DealSummaryAdapter);
  private readonly dealAdapter = inject(DealAdapter);
  private readonly termsheetAdapter = inject(TermsheetAdapter);

  list(query: DealListQuery): Observable<Page<DealSummary>> {
    let params = new HttpParams().set('page', query.page).set('page_size', query.pageSize);
    if (query.status) params = params.set('status', query.status);

    return this.http
      .get<unknown>(`${this.base}/deals`, { params, observe: 'response', context: endpoint(EP.list) })
      .pipe(
        map((res) => {
          const page = adaptPage(res.body, this.summaryAdapter, ctxOf(EP.list, res), this.config.listPolicy);
          this.reporter.rejectedItems(EP.list, page.rejected);
          return page;
        }),
      );
  }

  get(id: string): Observable<Deal> {
    return this.http
      .get<unknown>(`${this.base}/deals/${encodeURIComponent(id)}`, { observe: 'response', context: endpoint(EP.detail) })
      .pipe(map((res) => this.dealAdapter.fromApi(res.body, ctxOf(EP.detail, res))));
  }

  saveTermsheet(id: string, draft: TermsheetDraft): Observable<Termsheet> {
    const body = this.termsheetAdapter.toApi(draft);
    return this.http
      .put<unknown>(`${this.base}/deals/${encodeURIComponent(id)}/termsheet`, body, {
        observe: 'response',
        context: endpoint(EP.saveTermsheet),
      })
      .pipe(map((res) => this.termsheetAdapter.fromApi(res.body, ctxOf(EP.saveTermsheet, res))));
  }

  /**
   * [EXPERIMENTAL] httpResource (Angular 19.2+, still @experimental in 21.x).
   * Stable alternative: `get(id)` above + `toSignal()` or the signal store.
   * Must be called in an injection context (e.g. a component field initializer).
   * `parse` receives only the body, so the correlationId is not available to AdapterError here.
   */
  dealResource(id: Signal<string | undefined>): HttpResourceRef<Deal | undefined> {
    return httpResource(
      () => {
        const value = id();
        return value
          ? { url: `${this.base}/deals/${encodeURIComponent(value)}`, context: endpoint(EP.detail) }
          : undefined;
      },
      { parse: (raw: unknown) => this.dealAdapter.fromApi(raw, { endpoint: EP.detail }) },
    );
  }
}
```

### 7.3 Signal store

The store holds domain models and a `UiError`, nothing else. `tapResponse` keeps each `rxMethod` alive after an error.

```ts
// src/app/features/deals/state/deals.store.ts
import { computed, inject } from '@angular/core';
import { tapResponse } from '@ngrx/operators';
import { patchState, signalStore, withComputed, withMethods, withState } from '@ngrx/signals';
import { rxMethod } from '@ngrx/signals/rxjs-interop';
import { pipe, switchMap, tap } from 'rxjs';
import { toUiError, type UiError } from '../../../core/errors/ui-error';
import { DealsRepository, type Deal, type DealListQuery, type DealSummary, type TermsheetDraft } from '../data';

interface DealsState {
  readonly deals: readonly DealSummary[];
  readonly totalItems: number;
  /** Rows dropped by the skip-invalid policy; the UI shows a non-blocking notice when > 0. */
  readonly skippedCount: number;
  readonly selectedDeal: Deal | null;
  readonly loading: boolean;
  readonly saving: boolean;
  readonly error: UiError | null;
}

const initialState: DealsState = {
  deals: [],
  totalItems: 0,
  skippedCount: 0,
  selectedDeal: null,
  loading: false,
  saving: false,
  error: null,
};

/** Holds domain models only. It never sees a DTO, a schema, or an HttpErrorResponse. */
export const DealsStore = signalStore(
  { providedIn: 'root' },
  withState(initialState),
  withComputed(({ deals }) => ({
    editableDeals: computed(() => deals().filter((d) => d.isEditable)),
  })),
  withMethods((store, repo = inject(DealsRepository)) => ({
    loadDeals: rxMethod<DealListQuery>(
      pipe(
        tap(() => patchState(store, { loading: true, error: null })),
        switchMap((query) =>
          repo.list(query).pipe(
            tapResponse({
              next: (page) =>
                patchState(store, {
                  deals: page.items,
                  totalItems: page.totalItems,
                  skippedCount: page.rejected.length,
                  loading: false,
                }),
              error: (e: unknown) => patchState(store, { loading: false, error: toUiError(e) }),
            }),
          ),
        ),
      ),
    ),
    selectDeal: rxMethod<string>(
      pipe(
        tap(() => patchState(store, { loading: true, error: null, selectedDeal: null })),
        switchMap((id) =>
          repo.get(id).pipe(
            tapResponse({
              next: (deal) => patchState(store, { selectedDeal: deal, loading: false }),
              error: (e: unknown) => patchState(store, { loading: false, error: toUiError(e) }),
            }),
          ),
        ),
      ),
    ),
    saveTermsheet: rxMethod<{ readonly id: string; readonly draft: TermsheetDraft }>(
      pipe(
        tap(() => patchState(store, { saving: true, error: null })),
        switchMap(({ id, draft }) =>
          repo.saveTermsheet(id, draft).pipe(
            tapResponse({
              next: (termsheet) => {
                const current = store.selectedDeal();
                patchState(store, {
                  saving: false,
                  selectedDeal: current && current.id === id ? { ...current, termsheet } : current,
                });
              },
              error: (e: unknown) => patchState(store, { saving: false, error: toUiError(e) }),
            }),
          ),
        ),
      ),
    ),
  })),
);
```

### 7.4 Components: domain models only

`DealListComponent` is presentational. It uses `input()`, `computed()`, `@for … track` and `@if`, renders everything through interpolation, and gives `UNKNOWN` status an explicit look instead of crashing.

```ts
// src/app/features/deals/ui/deal-list.component.ts
import { DatePipe } from '@angular/common';
import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import type { DealStatus, DealSummary } from '../data';

/** Presentational: receives domain models, renders them with interpolation only (no innerHTML). */
@Component({
  selector: 'app-deal-list',
  imports: [DatePipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <table class="deals">
      <thead>
        <tr><th>Deal</th><th>Governing law</th><th>Stage</th><th>Status</th><th>Updated</th><th></th></tr>
      </thead>
      <tbody>
        @for (deal of visibleDeals(); track deal.id) {
          <tr>
            <td>{{ deal.displayName }}</td>
            <td>{{ deal.governingLaw || '—' }}</td>
            <td>{{ deal.stage }}</td>
            <td>
              @if (deal.status === 'UNKNOWN') {
                <span class="status status--unknown" title="Status not recognised by this version of the app">Unknown</span>
              } @else {
                <span class="status">{{ deal.status }}</span>
              }
            </td>
            <td>{{ deal.updatedAt | date: 'mediumDate' }}</td>
            <td>
              <button type="button" (click)="open.emit(deal.id)">{{ deal.isEditable ? 'Edit' : 'Open' }}</button>
            </td>
          </tr>
        } @empty {
          <tr><td colspan="6">No deals match these filters</td></tr>
        }
      </tbody>
    </table>
    <p class="count">{{ countLabel() }}</p>
  `,
})
export class DealListComponent {
  readonly deals = input.required<readonly DealSummary[]>();
  readonly statusFilter = input<DealStatus | 'ALL'>('ALL');
  readonly open = output<string>();

  protected readonly visibleDeals = computed(() => {
    const filter = this.statusFilter();
    return filter === 'ALL' ? this.deals() : this.deals().filter((d) => d.status === filter);
  });

  protected readonly countLabel = computed(() => `${this.visibleDeals().length} of ${this.deals().length} deals`);
}
```

```ts
// src/app/features/deals/ui/deals-page.component.ts
import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import type { DealStatus } from '../data';
import { DealsStore } from '../state/deals.store';
import { DealListComponent } from './deal-list.component';

/** Container: wires the store to the presentational list. */
@Component({
  selector: 'app-deals-page',
  imports: [DealListComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <h1>Deal Calendar</h1>
    @if (store.loading()) {
      <p role="status">Loading deals…</p>
    }
    @if (store.error(); as err) {
      <div role="alert" class="error">
        <strong>{{ err.title }}</strong> {{ err.message }}
        @if (err.correlationId) {
          <small>Reference: {{ err.correlationId }}</small>
        }
      </div>
    }
    @if (store.skippedCount() > 0) {
      <p class="notice">{{ store.skippedCount() }} deal(s) could not be displayed and were reported.</p>
    }
    <app-deal-list [deals]="store.deals()" [statusFilter]="status()" (open)="openDeal($event)" />
  `,
})
export class DealsPageComponent {
  protected readonly store = inject(DealsStore);
  private readonly router = inject(Router);
  protected readonly status = signal<DealStatus | 'ALL'>('ALL');

  constructor() {
    this.store.loadDeals({ page: 0, pageSize: 50 });
  }

  protected openDeal(id: string): void {
    void this.router.navigate(['/deals', id]);
  }
}
```

### 7.5 Functional HTTP interceptor

```ts
// src/app/core/http/api-error.interceptor.ts
import { HttpErrorResponse, type HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, throwError } from 'rxjs';
import { HttpApiError, NetworkError } from '../errors/app-errors';
import { ApiErrorAdapter } from './api-error.adapter';
import { CORRELATION_HEADER, ENDPOINT } from './endpoint-context';

/**
 * Converts every HttpErrorResponse into a typed error *before* repositories see it,
 * so no layer above ever reads a raw error body.
 */
export const apiErrorInterceptor: HttpInterceptorFn = (req, next) => {
  const adapter = inject(ApiErrorAdapter);
  const endpointTemplate = req.context.get(ENDPOINT);

  return next(req).pipe(
    catchError((err: unknown) => {
      if (!(err instanceof HttpErrorResponse)) return throwError(() => err);
      if (err.status === 0) return throwError(() => new NetworkError(endpointTemplate));

      const ctx = { endpoint: endpointTemplate, correlationId: err.headers.get(CORRELATION_HEADER) };
      const apiError = adapter.fromApiOrFallback(err.error, ctx);
      return throwError(() => new HttpApiError(err.status, endpointTemplate, apiError));
    }),
  );
};
```

### 7.6 Application config (zoneless)

```ts
// src/app/app.config.ts
import { provideHttpClient, withFetch, withInterceptors } from '@angular/common/http';
import {
  ErrorHandler,
  provideBrowserGlobalErrorListeners,
  provideZonelessChangeDetection,
  type ApplicationConfig,
} from '@angular/core';
import { provideRouter } from '@angular/router';
import { provideAdapters } from './core/adapters';
import { AppErrorHandler } from './core/errors/app-error-handler';
import { apiErrorInterceptor } from './core/http/api-error.interceptor';
import { routes } from './app.routes';

export const appConfig: ApplicationConfig = {
  providers: [
    provideZonelessChangeDetection(),
    provideBrowserGlobalErrorListeners(),
    provideRouter(routes),
    provideHttpClient(withFetch(), withInterceptors([apiErrorInterceptor])),
    provideAdapters(),
    { provide: ErrorHandler, useClass: AppErrorHandler },
  ],
};
```

```ts
// src/app/app.routes.ts
import type { Routes } from '@angular/router';

export const routes: Routes = [
  { path: 'deals', loadComponent: () => import('./features/deals/ui/deals-page.component').then((m) => m.DealsPageComponent) },
  { path: '', pathMatch: 'full', redirectTo: 'deals' },
];
```

---

## 8. Form Validation with Zod

### 8.1 One form schema

The form schema's **input** is what the user types (strings). Its **output** is the domain-shaped `TermsheetDraft` minus `status`, which is exactly what `toApi` serialises. Normalisation rules such as `500m` → 500 000 000 and `3.875%` → 0.03875 live here and nowhere else.

```ts
// src/app/features/deals/data/schemas/termsheet-form.schema.ts
import { z } from 'zod';
import {
  checkDateOrder,
  couponInput,
  isinCode,
  isoDate,
  leiCode,
  marketAmount,
  priceInput,
} from '../../../../core/adapters';

/**
 * The ONE schema for the term-sheet form. Its input is what the user typed (all strings);
 * its output is the domain-shaped draft that `TermsheetAdapter.toApi` serialises.
 */
export const TermsheetFormSchema = z
  .strictObject({
    isin: isinCode,
    issuerLei: leiCode,
    amount: marketAmount,
    denomination: marketAmount,
    price: priceInput,
    coupon: couponInput,
    tradeDate: isoDate,
    settlementDate: isoDate,
    maturityDate: isoDate,
  })
  .superRefine((v, ctx) => {
    checkDateOrder(
      { trade: v.tradeDate, settlement: v.settlementDate, maturity: v.maturityDate },
      { settlement: 'settlementDate', maturity: 'maturityDate' },
      ctx,
    );
  });

/** What the form controls hold. */
export type TermsheetFormValue = z.input<typeof TermsheetFormSchema>;
/** What a valid form produces. */
export type TermsheetFormOutput = z.output<typeof TermsheetFormSchema>;

export const emptyTermsheetForm = (): TermsheetFormValue => ({
  isin: '',
  issuerLei: '',
  amount: '',
  denomination: '',
  price: '',
  coupon: '',
  tradeDate: '',
  settlementDate: '',
  maturityDate: '',
});
```

### 8.2 `zodValidator(schema)` → `ValidatorFn` (Reactive Forms, stable)

Per-control validators come from `TermsheetFormSchema.shape.<field>`. In Zod v4, refinements do not wrap the object, so `.shape` stays available. One group validator runs the full schema, which covers the cross-field rules.

```ts
// src/app/core/forms/zod-validator.ts
import type { AbstractControl, FormGroup, ValidationErrors, ValidatorFn } from '@angular/forms';
import { z } from 'zod';

/** `{ isin: ['Invalid ISIN…'], settlementDate: ['Settlement…'] }` — path joined with dots. */
export type ZodFieldErrors = Readonly<Record<string, readonly string[]>>;

export function issuesToFieldErrors(issues: readonly z.core.$ZodIssue[]): ZodFieldErrors {
  const out: Record<string, string[]> = {};
  for (const issue of issues) {
    const key = issue.path.map(String).join('.') || '_root';
    (out[key] ??= []).push(issue.message);
  }
  return out;
}

/**
 * Reactive Forms bridge (stable). On a single control: validates that value.
 * On a FormGroup: validates the whole value, so cross-field refinements run too.
 * Error key is always `zod`; value is the per-path message map.
 */
export function zodValidator(schema: z.ZodType): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const result = schema.safeParse(control.value);
    return result.success ? null : { zod: issuesToFieldErrors(result.error.issues) };
  };
}

const isFieldErrors = (v: unknown): v is ZodFieldErrors => typeof v === 'object' && v !== null;

/**
 * First message for a field: the control's own error first, then the group's cross-field error at that path.
 * Only reported once the user has touched the control, to avoid shouting on an empty form.
 */
export function fieldError(form: FormGroup, path: string): string | null {
  const control = form.get(path);
  if (!control?.touched) return null;
  const own: unknown = control.errors?.['zod'];
  if (isFieldErrors(own)) {
    const first = Object.values(own)[0]?.[0];
    if (first) return first;
  }
  const group: unknown = form.errors?.['zod'];
  return isFieldErrors(group) ? (group[path]?.[0] ?? null) : null;
}
```

```ts
// src/app/features/deals/ui/termsheet-form.component.ts
import { ChangeDetectionStrategy, Component, effect, inject, input } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { fieldError, zodValidator } from '../../../core/forms/zod-validator';
import { TermsheetFormSchema, emptyTermsheetForm, type TermsheetFormValue } from '../data';
import { DealsStore } from '../state/deals.store';

const S = TermsheetFormSchema.shape;

/** Reactive Forms (stable): per-control validators from the schema's fields + one group validator for cross-field rules. */
@Component({
  selector: 'app-termsheet-form',
  imports: [ReactiveFormsModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <form [formGroup]="form" (ngSubmit)="submit()" novalidate>
      <label>ISIN <input formControlName="isin" autocomplete="off" /></label>
      @if (error('isin'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Issuer LEI <input formControlName="issuerLei" autocomplete="off" /></label>
      @if (error('issuerLei'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Amount <input formControlName="amount" placeholder="500m" /></label>
      @if (error('amount'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Denomination <input formControlName="denomination" placeholder="100k" /></label>
      @if (error('denomination'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Price (% of par) <input formControlName="price" placeholder="99.9" /></label>
      @if (error('price'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Coupon <input formControlName="coupon" placeholder="3.875%" /></label>
      @if (error('coupon'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Trade date <input type="date" formControlName="tradeDate" /></label>
      @if (error('tradeDate'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Settlement date <input type="date" formControlName="settlementDate" /></label>
      @if (error('settlementDate'); as msg) { <span class="field-error">{{ msg }}</span> }

      <label>Maturity date <input type="date" formControlName="maturityDate" /></label>
      @if (error('maturityDate'); as msg) { <span class="field-error">{{ msg }}</span> }

      <button type="submit" [disabled]="store.saving()">Save draft</button>
    </form>
  `,
})
export class TermsheetFormComponent {
  readonly dealId = input.required<string>();
  readonly initialValue = input<TermsheetFormValue>(emptyTermsheetForm());

  protected readonly store = inject(DealsStore);
  private readonly fb = inject(NonNullableFormBuilder);

  protected readonly form = this.fb.group(
    {
      isin: ['', zodValidator(S.isin)],
      issuerLei: ['', zodValidator(S.issuerLei)],
      amount: ['', zodValidator(S.amount)],
      denomination: ['', zodValidator(S.denomination)],
      price: ['', zodValidator(S.price)],
      coupon: ['', zodValidator(S.coupon)],
      tradeDate: ['', zodValidator(S.tradeDate)],
      settlementDate: ['', zodValidator(S.settlementDate)],
      maturityDate: ['', zodValidator(S.maturityDate)],
    },
    { validators: zodValidator(TermsheetFormSchema) },
  );

  constructor() {
    effect(() => this.form.reset(this.initialValue()));
  }

  protected error(path: keyof TermsheetFormValue): string | null {
    return fieldError(this.form, path);
  }

  protected submit(): void {
    this.form.markAllAsTouched();
    const parsed = TermsheetFormSchema.safeParse(this.form.getRawValue());
    if (!parsed.success) return;
    this.store.saveTermsheet({ id: this.dealId(), draft: { ...parsed.data, status: 'DRAFT' } });
  }
}
```

### 8.3 Signal Forms **[EXPERIMENTAL]**

`@angular/forms/signals` is `@experimental 21.0.0`. Because Zod is a Standard Schema, the same `TermsheetFormSchema` validates the form directly. When the schema transforms types, use the function form `validateStandardSchema(path, () => schema)`; otherwise Angular infers the model from the schema's *output* and type-checking fails. **Stable alternative:** §8.2.

```ts
// src/app/features/deals/ui/termsheet-signal-form.component.ts
// [EXPERIMENTAL] Signal Forms (@angular/forms/signals, @experimental 21.0.0).
// Stable alternative: TermsheetFormComponent (Reactive Forms + zodValidator).
// Directive was `[field]` in 21.0 and is `[formField]` (FormField) in later 21.x — pin your minor version.
import { ChangeDetectionStrategy, Component, inject, input, signal } from '@angular/core';
import { FormField, form, validateStandardSchema } from '@angular/forms/signals';
import { TermsheetFormSchema, emptyTermsheetForm, type TermsheetFormValue } from '../data';
import { DealsStore } from '../state/deals.store';

@Component({
  selector: 'app-termsheet-signal-form',
  imports: [FormField],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <form (submit)="submit($event)" novalidate>
      <label>ISIN <input [formField]="termsForm.isin" /></label>
      @if (termsForm.isin().touched() && termsForm.isin().invalid()) {
        <span class="field-error">{{ termsForm.isin().errors()[0]?.message }}</span>
      }

      <label>Settlement date <input type="date" [formField]="termsForm.settlementDate" /></label>
      @if (termsForm.settlementDate().touched() && termsForm.settlementDate().invalid()) {
        <span class="field-error">{{ termsForm.settlementDate().errors()[0]?.message }}</span>
      }
      <!-- remaining fields follow the same pattern -->

      <button type="submit" [disabled]="store.saving()">Save draft</button>
    </form>
  `,
})
export class TermsheetSignalFormComponent {
  readonly dealId = input.required<string>();
  protected readonly store = inject(DealsStore);

  protected readonly model = signal<TermsheetFormValue>(emptyTermsheetForm());

  /**
   * Zod implements Standard Schema, so the same schema validates here with no bridge code; issue paths map to fields.
   * The function form is required: passing the schema directly makes Angular infer the model from the schema's
   * OUTPUT (numbers, Dates), which does not match the string-typed form model.
   */
  protected readonly termsForm = form(this.model, (path) => {
    validateStandardSchema(path, () => TermsheetFormSchema);
  });

  protected submit(event: Event): void {
    event.preventDefault();
    const parsed = TermsheetFormSchema.safeParse(this.model());
    if (!parsed.success) return;
    this.store.saveTermsheet({ id: this.dealId(), draft: { ...parsed.data, status: 'DRAFT' } });
  }
}
```

### 8.4 Issue path → control mapping

| Zod issue path | Control | Source |
|---|---|---|
| `['isin']` | `isin` | control validator (`S.isin`) |
| `['settlementDate']` | `settlementDate` | group validator (`checkDateOrder`) |
| `['maturityDate']` | `maturityDate` | group validator |
| `[]` | form-level `_root` | group validator |

`fieldError(form, path)` shows the control's own message first, then any cross-field message at that path, and only once the control has been touched.

---

## 9. Error Handling & Observability

### 9.1 Taxonomy

| Kind | Raised by | User sees | Logged |
|---|---|---|---|
| `network` | interceptor (status 0) | "You appear to be offline" (retryable) | endpoint template |
| `http` | interceptor (≥ 400, not business) | "Service unavailable" (5xx, retryable) or "Request failed" | status, endpoint, `ApiError.code`, correlationId |
| `contract` | adapter (`AdapterError`) | "Data could not be displayed" + reference ID | entity, endpoint, correlationId, `path:code` list |
| `business` | interceptor (409/422 + `reasonCode`) | Mapped `reasonCode` message, or the server message | reasonCode, correlationId |
| unknown enum | `enumWithFallback` | "Unknown" badge; row still renders | field, enum literal |

**Never logged:** request or response bodies, issue messages, ISINs, LEIs, amounts, user input, concrete URLs.

```ts
// src/app/core/errors/app-errors.ts
import { AdapterError } from '../adapters/adapter-error';
import type { ApiError } from '../http/api-error.adapter';

/** No response at all: offline, DNS, CORS, aborted. */
export class NetworkError extends Error {
  override readonly name = 'NetworkError';
  constructor(readonly endpoint: string) {
    super(`Network failure calling ${endpoint}`);
  }
}

/** The server answered with a non-2xx status and (ideally) an ApiError body. */
export class HttpApiError extends Error {
  override readonly name = 'HttpApiError';
  constructor(
    readonly status: number,
    readonly endpoint: string,
    readonly apiError: ApiError,
  ) {
    super(`HTTP ${status} from ${endpoint}: ${apiError.code}`);
  }

  /** 409/422 with a reasonCode = the backend rejected a business rule, not a technical fault. */
  get isBusinessRule(): boolean {
    return (this.status === 409 || this.status === 422) && this.apiError.reasonCode !== null;
  }
}

export type ErrorKind = 'network' | 'http' | 'contract' | 'business' | 'unexpected';

export function classifyError(error: unknown): ErrorKind {
  if (error instanceof NetworkError) return 'network';
  if (error instanceof AdapterError) return 'contract';
  if (error instanceof HttpApiError) return error.isBusinessRule ? 'business' : 'http';
  return 'unexpected';
}
```

```ts
// src/app/core/errors/ui-error.ts
import { AdapterError } from '../adapters/adapter-error';
import { HttpApiError, classifyError, type ErrorKind } from './app-errors';

/** The only error shape components and stores hold. Plain data, safe to render with interpolation. */
export interface UiError {
  readonly kind: ErrorKind;
  readonly title: string;
  readonly message: string;
  readonly correlationId: string | null;
  readonly retryable: boolean;
}

/** Business reason codes the UI knows how to phrase. Unknown codes fall back to the server message. */
const BUSINESS_MESSAGES: Readonly<Record<string, string>> = {
  ISIN_ALREADY_USED: 'This ISIN is already used by another deal.',
  DEAL_LOCKED: 'This deal is no longer editable.',
  SETTLEMENT_BEFORE_TRADE: 'Settlement date must be on or after trade date.',
};

export function toUiError(error: unknown): UiError {
  const kind = classifyError(error);
  switch (kind) {
    case 'network':
      return { kind, title: 'You appear to be offline', message: 'Check your connection and try again.', correlationId: null, retryable: true };
    case 'contract': {
      const correlationId = error instanceof AdapterError ? error.correlationId : null;
      return { kind, title: 'Data could not be displayed', message: 'We received data in an unexpected format. The issue has been reported.', correlationId, retryable: false };
    }
    case 'business': {
      const api = error instanceof HttpApiError ? error.apiError : null;
      const known = api?.reasonCode ? BUSINESS_MESSAGES[api.reasonCode] : undefined;
      return { kind, title: 'Request not allowed', message: known ?? api?.message ?? 'The request was rejected.', correlationId: api?.correlationId ?? null, retryable: false };
    }
    case 'http': {
      const http = error instanceof HttpApiError ? error : null;
      const retryable = http !== null && http.status >= 500;
      return { kind, title: retryable ? 'Service unavailable' : 'Request failed', message: retryable ? 'Please try again shortly.' : 'The request could not be completed.', correlationId: http?.apiError.correlationId ?? null, retryable };
    }
    default:
      return { kind, title: 'Something went wrong', message: 'Please reload the page.', correlationId: null, retryable: false };
  }
}
```

```ts
// src/app/core/errors/contract-reporter.ts
import { Injectable, InjectionToken, inject, isDevMode } from '@angular/core';
import type { RejectedItem } from '../adapters/adapter';
import type { AdapterError } from '../adapters/adapter-error';
import type { ContractWarning } from '../adapters/contract-warnings';

/** Transport for telemetry (Sentry, Datadog, OTEL…). Receives log-safe records only. */
export type TelemetrySink = (event: string, record: Readonly<Record<string, unknown>>) => void;

export const TELEMETRY_SINK = new InjectionToken<TelemetrySink>('TELEMETRY_SINK', {
  providedIn: 'root',
  factory: () => (event, record) => console.info(`[telemetry] ${event}`, record),
});

/** Single choke point for contract diagnostics, so the "no PII, no payloads" rule is enforced in one file. */
@Injectable({ providedIn: 'root' })
export class ContractReporter {
  private readonly send = inject(TELEMETRY_SINK);

  violation(error: AdapterError): void {
    this.send('contract.violation', error.toLogRecord());
    if (isDevMode()) console.error(error.message);
  }

  rejectedItems(endpoint: string, rejected: readonly RejectedItem[]): void {
    if (rejected.length === 0) return;
    this.send('contract.items_skipped', {
      endpoint,
      count: rejected.length,
      samples: rejected.slice(0, 5).map((r) => ({ index: r.index, ...r.error.toLogRecord() })),
    });
  }

  warn(warning: ContractWarning): void {
    this.send('contract.warning', { kind: warning.kind, field: warning.field, value: warning.value });
  }
}
```

### 9.2 Dev vs prod

| Concern | Dev (`isDevMode()`) | Prod |
|---|---|---|
| List policy | `fail-fast` | `skip-invalid` |
| Unhandled `AdapterError` | `z.prettifyError` to console, rethrow | Report and continue |
| Unknown enum | Warning to console via telemetry sink | Warning to telemetry |

```ts
// src/app/core/errors/app-error-handler.ts
import { ErrorHandler, Injectable, inject, isDevMode } from '@angular/core';
import { z } from 'zod';
import { AdapterError } from '../adapters/adapter-error';
import { ContractReporter } from './contract-reporter';

/**
 * Last line of defence for errors no store handled.
 * Dev: print the full Zod tree (z.prettifyError) and rethrow so the overlay shows it.
 * Prod: report a log-safe record and keep the app alive.
 */
@Injectable()
export class AppErrorHandler implements ErrorHandler {
  private readonly reporter = inject(ContractReporter);

  handleError(error: unknown): void {
    if (error instanceof AdapterError) {
      this.reporter.violation(error);
      if (isDevMode()) {
        console.error(`${error.message}\n${z.prettifyError(error.zodError)}`);
        throw error;
      }
      return;
    }
    console.error(error);
  }
}
```

---

## 10. Testing Strategy (Vitest)

Angular 21's `ng test` runs Vitest. Adapters are tested through `TestBed.inject` with a fixed `CLOCK`. The contract suite runs in plain Node, outside Angular.

### 10.1 Fixtures from OpenAPI examples

```ts
// src/testing/fixtures/deals.fixtures.ts
// Copied from the `example` blocks of openapi/deals-api.json. The contract test keeps them in sync.
export const termsheetWireExample = {
  isin: 'XS2845613707',
  issuer_lei: '5493001KJTIIGC8Y1R12',
  amount: '300000000',
  denomination: '100000',
  price: '99.9',
  coupon: '0.0425',
  trade_date: '2026-10-02',
  settlement_date: '2026-10-05',
  maturity_date: '2031-10-05',
  status: 'DRAFT',
};

export const dealSummaryWireExample = {
  deal_id: 'd-51x5rt',
  deal_code: '51X5RT',
  issuer_name: 'Acme Corporation',
  governing_law: 'German Law',
  stage: 'SETTLEMENT',
  status: 'APPROVED',
  updated_at: '2026-09-29T10:15:00Z',
};

export const draftSummaryWireExample = {
  deal_id: 'd-honojq',
  deal_code: 'HONOJQ',
  issuer_name: null,
  governing_law: null,
  stage: 'TERMS',
  status: 'DRAFT',
  updated_at: '2026-09-29T08:00:00Z',
};

export const dealWireExample = {
  ...dealSummaryWireExample,
  created_at: '2026-09-28T07:00:00Z',
  termsheet: termsheetWireExample,
  server_only_field: 'stripped by z.object',
};

export const pageWireExample = {
  items: [dealSummaryWireExample, draftSummaryWireExample],
  page: 0,
  page_size: 50,
  total_items: 2,
};

/** Fixed "today" for derived fields: 2026-11-11 → maturity 2031-10-05 is 1789 days away. */
export const FIXED_NOW = new Date('2026-11-11T15:30:00Z');
```

### 10.2 Adapter unit tests

These cover a valid DTO, a missing optional value, an unknown enum, a malformed date, a bad decimal, a bad LEI checksum, cross-field rules, the `toApi` round trip, and the exact wire shape.

```ts
// src/app/features/deals/data/adapters/termsheet.adapter.spec.ts
import { TestBed } from '@angular/core/testing';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import {
  AdapterError,
  CLOCK,
  resetContractWarningSink,
  setContractWarningSink,
  type ContractWarning,
} from '../../../../core/adapters';
import { FIXED_NOW, termsheetWireExample } from '../../../../../testing/fixtures/deals.fixtures';
import { TermsheetAdapter } from './termsheet.adapter';

const ctx = { endpoint: 'GET /deals/{id}', correlationId: 'CORR-1' };

describe('TermsheetAdapter', () => {
  let adapter: TermsheetAdapter;
  let warnings: ContractWarning[];

  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [{ provide: CLOCK, useValue: { now: () => FIXED_NOW } }] });
    adapter = TestBed.inject(TermsheetAdapter);
    warnings = [];
    setContractWarningSink((w) => warnings.push(w));
  });

  afterEach(() => resetContractWarningSink());

  it('maps a valid DTO to the domain model with derived fields', () => {
    const ts = adapter.fromApi(termsheetWireExample, ctx);
    expect(ts).toEqual({
      isin: 'XS2845613707',
      issuerLei: '5493001KJTIIGC8Y1R12',
      amount: 300_000_000,
      denomination: 100_000,
      price: 99.9,
      coupon: 0.0425,
      tradeDate: new Date('2026-10-02T00:00:00.000Z'),
      settlementDate: new Date('2026-10-05T00:00:00.000Z'),
      maturityDate: new Date('2031-10-05T00:00:00.000Z'),
      status: 'DRAFT',
      isEditable: true,
      daysToMaturity: 1789,
    });
  });

  it('accepts a missing optional value (null coupon)', () => {
    expect(adapter.fromApi({ ...termsheetWireExample, coupon: null }, ctx).coupon).toBeNull();
  });

  it('maps an unknown status to UNKNOWN, warns once, and is not editable', () => {
    const ts = adapter.fromApi({ ...termsheetWireExample, status: 'FROZEN' }, ctx);
    expect(ts.status).toBe('UNKNOWN');
    expect(ts.isEditable).toBe(false);
    expect(warnings).toEqual([{ kind: 'unknown-enum', field: 'Termsheet.status', value: 'FROZEN' }]);
  });

  it('throws AdapterError with path, endpoint and correlationId on a malformed date', () => {
    const run = () => adapter.fromApi({ ...termsheetWireExample, trade_date: '02/10/2026' }, ctx);
    expect(run).toThrow(AdapterError);
    try {
      run();
    } catch (e) {
      if (!(e instanceof AdapterError)) throw e;
      expect(e.endpoint).toBe('GET /deals/{id}');
      expect(e.correlationId).toBe('CORR-1');
      expect(e.issues.map((i) => i.path.join('.'))).toContain('trade_date');
    }
  });

  it.each([['1,000,000'], ['1e9'], ['abc'], ['']])('rejects decimal %j', (amount) => {
    expect(() => adapter.fromApi({ ...termsheetWireExample, amount }, ctx)).toThrow(AdapterError);
  });

  it('rejects an LEI that matches the format but fails the MOD 97-10 checksum', () => {
    expect(() => adapter.fromApi({ ...termsheetWireExample, issuer_lei: 'REGDAMDMXPV46GTQF255' }, ctx)).toThrow(AdapterError);
  });

  it('rejects settlement before trade and maturity not after settlement', () => {
    const bad = { ...termsheetWireExample, settlement_date: '2026-10-01', maturity_date: '2026-10-01' };
    try {
      adapter.fromApi(bad, ctx);
      expect.unreachable();
    } catch (e) {
      if (!(e instanceof AdapterError)) throw e;
      expect(e.issues.map((i) => i.path.join('.'))).toEqual(['settlement_date', 'maturity_date']);
    }
  });

  it('round-trips: fromApi(toApi(x)) equals x', () => {
    const x = adapter.fromApi(termsheetWireExample, ctx);
    expect(adapter.fromApi(adapter.toApi(x), ctx)).toEqual(x);
  });

  it('serialises to the exact wire shape', () => {
    expect(adapter.toApi(adapter.fromApi(termsheetWireExample, ctx))).toEqual(termsheetWireExample);
  });

  it('refuses to serialise an UNKNOWN status', () => {
    const x = adapter.fromApi({ ...termsheetWireExample, status: 'FROZEN' }, ctx);
    expect(() => adapter.toApi(x)).toThrow(RangeError);
  });

  it('never mutates its input', () => {
    const input = structuredClone(termsheetWireExample);
    adapter.fromApi(input, ctx);
    expect(input).toEqual(termsheetWireExample);
  });
});
```

```ts
// src/app/features/deals/data/adapters/deal-summary.adapter.spec.ts
import { TestBed } from '@angular/core/testing';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { AdapterError, resetContractWarningSink, setContractWarningSink } from '../../../../core/adapters';
import { dealSummaryWireExample, draftSummaryWireExample } from '../../../../../testing/fixtures/deals.fixtures';
import { DealSummaryAdapter } from './deal-summary.adapter';

const ctx = { endpoint: 'GET /deals' };

describe('DealSummaryAdapter', () => {
  let adapter: DealSummaryAdapter;

  beforeEach(() => {
    adapter = TestBed.inject(DealSummaryAdapter);
    setContractWarningSink(() => undefined);
  });
  afterEach(() => resetContractWarningSink());

  it('derives displayName and isEditable', () => {
    const approved = adapter.fromApi(dealSummaryWireExample, ctx);
    expect(approved.displayName).toBe('Acme Corporation · Deal 51X5RT');
    expect(approved.isEditable).toBe(false);
    expect(approved.updatedAt).toEqual(new Date('2026-09-29T10:15:00Z'));
  });

  it('replaces null issuer and law with non-null defaults', () => {
    const draft = adapter.fromApi(draftSummaryWireExample, ctx);
    expect(draft.issuerName).toBe('');
    expect(draft.governingLaw).toBe('');
    expect(draft.displayName).toBe('Deal HONOJQ');
    expect(draft.isEditable).toBe(true);
  });

  describe('fromApiList policy', () => {
    const list = [dealSummaryWireExample, { ...dealSummaryWireExample, updated_at: 'yesterday' }, draftSummaryWireExample];

    it('skip-invalid: drops the bad row, reports its index, keeps the rest', () => {
      const result = adapter.fromApiList(list, ctx, 'skip-invalid');
      expect(result.items.map((d) => d.code)).toEqual(['51X5RT', 'HONOJQ']);
      expect(result.rejected).toHaveLength(1);
      expect(result.rejected[0]?.index).toBe(1);
      expect(result.rejected[0]?.error.toLogRecord()['issues']).toEqual(['updated_at:invalid_format']);
    });

    it('fail-fast: throws on the first bad row', () => {
      expect(() => adapter.fromApiList(list, ctx, 'fail-fast')).toThrow(AdapterError);
    });

    it('throws when the payload is not an array at all', () => {
      expect(() => adapter.fromApiList({ items: [] }, ctx, 'skip-invalid')).toThrow(AdapterError);
    });
  });
});
```

### 10.3 Schema tests

```ts
// src/app/features/deals/data/schemas/schemas.spec.ts
import { describe, expect, it } from 'vitest';
import { PaginatedSchema } from '../../../../core/adapters';
import { ApiErrorDtoSchema } from '../../../../core/http/api-error.schema';
import { dealWireExample, pageWireExample } from '../../../../../testing/fixtures/deals.fixtures';
import { DealDtoSchema, DealSummaryDtoSchema } from './deal.schema';
import { TermsheetFormSchema } from './termsheet-form.schema';
import { TermsheetRequestDtoSchema } from './termsheet.schema';

describe('DTO schemas against OpenAPI examples', () => {
  it('parses the paginated deal list example', () => {
    expect(PaginatedSchema(DealSummaryDtoSchema).safeParse(pageWireExample).success).toBe(true);
  });

  it('parses the deal detail example and strips unknown keys (z.object)', () => {
    const parsed = DealDtoSchema.parse(dealWireExample);
    expect('server_only_field' in parsed).toBe(false);
  });

  it('request schema is strict: an extra key is rejected', () => {
    const r = TermsheetRequestDtoSchema.safeParse({ ...dealWireExample.termsheet, extra: 1 });
    expect(r.success).toBe(false);
  });

  it('ApiError accepts both snake_case and camelCase keys (z.looseObject)', () => {
    expect(ApiErrorDtoSchema.safeParse({ code: 'X', message: 'm', reasonCode: 'R' }).success).toBe(true);
    expect(ApiErrorDtoSchema.safeParse({ code: 'X', message: 'm', reason_code: 'R', trace: 't' }).success).toBe(true);
  });
});

describe('TermsheetFormSchema (human input)', () => {
  const valid = {
    isin: ' xs1234567896 ',
    issuerLei: '5493001kjtiigc8y1r12',
    amount: '500m',
    denomination: '100k',
    price: '99.9%',
    coupon: '3.875%',
    tradeDate: '2026-10-02',
    settlementDate: '2026-10-05',
    maturityDate: '2031-10-05',
  };

  it('normalises shorthand, case and percentages', () => {
    const out = TermsheetFormSchema.parse(valid);
    expect(out).toMatchObject({ isin: 'XS1234567896', issuerLei: '5493001KJTIIGC8Y1R12', amount: 500_000_000, denomination: 100_000, price: 99.9, coupon: 0.03875 });
  });

  it('treats an empty coupon as null', () => {
    expect(TermsheetFormSchema.parse({ ...valid, coupon: '' }).coupon).toBeNull();
  });

  it('rejects a bare coupon above 1 (ambiguous percent)', () => {
    expect(TermsheetFormSchema.safeParse({ ...valid, coupon: '3.875' }).success).toBe(false);
  });

  it('reports cross-field errors on the later date', () => {
    const r = TermsheetFormSchema.safeParse({ ...valid, settlementDate: '2026-10-01' });
    expect(r.success).toBe(false);
    expect(r.error?.issues.map((i) => i.path.join('.'))).toEqual(['settlementDate']);
  });

  it('rejects a bad ISIN check digit', () => {
    expect(TermsheetFormSchema.safeParse({ ...valid, isin: 'XS1234567890' }).success).toBe(false);
  });
});
```

### 10.4 Repository test with `provideHttpClientTesting()`

```ts
// src/app/features/deals/data/deals.repository.spec.ts
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { firstValueFrom } from 'rxjs';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ADAPTER_CONFIG, AdapterError, CLOCK } from '../../../core/adapters';
import { HttpApiError, NetworkError } from '../../../core/errors/app-errors';
import { TELEMETRY_SINK } from '../../../core/errors/contract-reporter';
import { apiErrorInterceptor } from '../../../core/http/api-error.interceptor';
import { FIXED_NOW, dealSummaryWireExample, dealWireExample, pageWireExample } from '../../../../testing/fixtures/deals.fixtures';
import { DealsRepository } from './deals.repository';

describe('DealsRepository', () => {
  let repo: DealsRepository;
  let http: HttpTestingController;
  const telemetry = vi.fn();

  beforeEach(() => {
    telemetry.mockReset();
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([apiErrorInterceptor])),
        provideHttpClientTesting(),
        { provide: CLOCK, useValue: { now: () => FIXED_NOW } },
        { provide: ADAPTER_CONFIG, useValue: { listPolicy: 'skip-invalid' } },
        { provide: TELEMETRY_SINK, useValue: telemetry },
      ],
    });
    repo = TestBed.inject(DealsRepository);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('list(): returns domain models and reports skipped rows', async () => {
    const result = firstValueFrom(repo.list({ page: 0, pageSize: 50 }));
    const req = http.expectOne((r) => r.url === '/api/deals' && r.params.get('page_size') === '50');
    req.flush(
      { ...pageWireExample, items: [...pageWireExample.items, { ...dealSummaryWireExample, deal_id: '' }] },
      { headers: { 'X-Correlation-Id': 'CORR-9' } },
    );

    const page = await result;
    expect(page.items.map((d) => d.displayName)).toEqual(['Acme Corporation · Deal 51X5RT', 'Deal HONOJQ']);
    expect(page.rejected).toHaveLength(1);
    expect(telemetry).toHaveBeenCalledWith('contract.items_skipped', expect.objectContaining({ endpoint: 'GET /deals', count: 1 }));
  });

  it('get(): a contract violation surfaces as AdapterError with the correlationId', async () => {
    const result = firstValueFrom(repo.get('d-51x5rt'));
    http.expectOne('/api/deals/d-51x5rt').flush({ ...dealWireExample, created_at: 42 }, { headers: { 'X-Correlation-Id': 'CORR-7' } });
    await expect(result).rejects.toSatisfy((e: unknown) => e instanceof AdapterError && e.correlationId === 'CORR-7');
  });

  it('get(): an ApiError body is adapted by the interceptor into HttpApiError', async () => {
    const result = firstValueFrom(repo.get('d-1'));
    http.expectOne('/api/deals/d-1').flush(
      { code: 'DEAL_LOCKED', message: 'locked', reasonCode: 'DEAL_LOCKED', correlation_id: 'CORR-3' },
      { status: 422, statusText: 'Unprocessable Entity' },
    );
    await expect(result).rejects.toSatisfy(
      (e: unknown) => e instanceof HttpApiError && e.isBusinessRule && e.apiError.correlationId === 'CORR-3',
    );
  });

  it('get(): a status-0 failure becomes NetworkError', async () => {
    const result = firstValueFrom(repo.get('d-1'));
    http.expectOne('/api/deals/d-1').error(new ProgressEvent('error'), { status: 0 });
    await expect(result).rejects.toBeInstanceOf(NetworkError);
  });

  it('saveTermsheet(): sends the strict wire DTO', async () => {
    const deal = await (async () => {
      const p = firstValueFrom(repo.get('d-51x5rt'));
      http.expectOne('/api/deals/d-51x5rt').flush(dealWireExample);
      return p;
    })();
    const saved = firstValueFrom(repo.saveTermsheet('d-51x5rt', { ...deal.termsheet, status: 'IN_REVIEW' }));
    const req = http.expectOne('/api/deals/d-51x5rt/termsheet');
    expect(req.request.method).toBe('PUT');
    expect(req.request.body).toEqual({ ...dealWireExample.termsheet, status: 'IN_REVIEW' });
    req.flush({ ...dealWireExample.termsheet, status: 'IN_REVIEW' });
    expect((await saved).isEditable).toBe(false);
  });
});
```

### 10.5 Contract drift test (CI gate)

The suite fails when an OpenAPI example stops parsing, when the backend makes a property required that the UI does not know, or when the UI expects a key the backend no longer documents. It has been verified to fail on a mutated example.

```ts
// contract/deals-api.contract.spec.ts
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { z } from 'zod';
import { ApiErrorDtoSchema } from '../src/app/core/http/api-error.schema';
import { DealDtoSchema, DealSummaryDtoSchema } from '../src/app/features/deals/data/schemas/deal.schema';
import { TermsheetDtoSchema } from '../src/app/features/deals/data/schemas/termsheet.schema';

/** Only the slice of OpenAPI 3.1 we read — parsed with Zod too, so a malformed spec fails loudly. */
const OpenApiDocSchema = z.object({
  components: z.object({
    schemas: z.record(
      z.string(),
      z.looseObject({
        required: z.array(z.string()).default([]),
        properties: z.record(z.string(), z.unknown()).default({}),
        example: z.unknown(),
      }),
    ),
  }),
});

const doc = OpenApiDocSchema.parse(JSON.parse(readFileSync(resolve(__dirname, '../openapi/deals-api.json'), 'utf8')));

/** OpenAPI component name → the Zod schema that guards it. Adding an endpoint = adding a row. */
const CONTRACTS = {
  DealSummary: DealSummaryDtoSchema,
  Deal: DealDtoSchema,
  TermsheetInput: TermsheetDtoSchema,
  ApiError: ApiErrorDtoSchema,
} as const satisfies Record<string, z.ZodObject>;

describe.each(Object.entries(CONTRACTS))('OpenAPI contract: %s', (name, schema) => {
  const component = doc.components.schemas[name];

  it('exists in the OpenAPI document', () => {
    expect(component, `components.schemas.${name} missing`).toBeDefined();
  });

  it('its example parses with the Zod schema', () => {
    const result = schema.safeParse(component?.example);
    expect(result.success, result.success ? '' : z.prettifyError(result.error)).toBe(true);
  });

  it('every OpenAPI-required property is known to the Zod schema', () => {
    const zodKeys = new Set(Object.keys(schema.shape));
    const missing = (component?.required ?? []).filter((k) => !zodKeys.has(k));
    expect(missing, `required by backend but unknown to the UI: ${missing.join(', ')}`).toEqual([]);
  });

  it('every Zod key still exists in OpenAPI (renames/removals)', () => {
    const apiKeys = new Set(Object.keys(component?.properties ?? {}));
    // ApiError accepts both casings on purpose; only snake_case appears in the spec.
    const tolerated = new Set(['reasonCode', 'correlationId']);
    const gone = Object.keys(schema.shape).filter((k) => !apiKeys.has(k) && !tolerated.has(k));
    expect(gone, `UI expects keys the backend no longer documents: ${gone.join(', ')}`).toEqual([]);
  });
});
```

```ts
// vitest.contract.config.ts
import { defineConfig } from 'vitest/config';

/** Node-only run for CI: no Angular TestBed, no DOM. Fails the build on OpenAPI ↔ Zod drift. */
export default defineConfig({
  test: {
    environment: 'node',
    include: ['contract/**/*.spec.ts'],
  },
});
```

```yaml
# .github/workflows/api-contract.yml
name: api-contract
on:
  pull_request:
  schedule:
    - cron: '0 6 * * *'   # also catches backend changes between frontend PRs
jobs:
  contract:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
          cache: npm
      - run: npm ci
      - run: curl -fsSL "$OPENAPI_URL" -o openapi/deals-api.json
        env:
          OPENAPI_URL: ${{ vars.DEALS_OPENAPI_URL }}
      - run: npx vitest run --config vitest.contract.config.ts
```

---

## 11. Performance & Security

### 11.1 Parsing cost

- Parsing is linear in rows × fields. Keep list schemas minimal (`DealSummaryDtoSchema` has 7 fields) and parse the term sheet only on the detail call.
- Parse **once, at the boundary**. Never parse inside `computed()`, templates or store selectors. The store holds already-adapted values.
- `skip-invalid` costs one `safeParse` per row, the same as fail-fast; its only extra work is collecting rejects.
- For pages above ~5 000 rows, paginate server-side first. If that is impossible, run `adaptPage` in a Web Worker and post domain objects back, rehydrating `Date` values.
- Measure with `performance.mark` around `adaptPage` in a production build before optimising.

### 11.2 Security

- **Never trust API data.** The body is `unknown` until parsed. String fields carry `.max()` limits, so a hostile payload cannot push megabyte strings into the DOM.
- **Unknown keys are stripped twice:** `z.object` removes them, and the adapter's explicit field-by-field mapping is a second, independent strip. Spreading a DTO into a domain object is banned.
- **No `innerHTML` and no `bypassSecurityTrust*` with adapted strings.** Render through interpolation, which Angular escapes. CI runs `! grep -rnE "\[innerHTML\]|bypassSecurityTrust" src/app`.
- Telemetry receives `toLogRecord()` output only (see §9.1).

---

## 12. Migration Plan

Each step ships on its own and leaves the app green. Migrate one endpoint at a time, starting with the deal list.

1. **Add the core.** Merge `core/adapters`, `core/errors`, `core/http` and `provideAdapters()`, with no consumers yet. Nothing changes at runtime.
2. **Add the interceptor.** Register `apiErrorInterceptor`. Existing code that catches `HttpErrorResponse` must now catch `HttpApiError` or `NetworkError`; update those catch sites in the same PR.
3. **Write the first schema from real traffic.** Author `DealSummaryDtoSchema`, add the contract test row and fixtures, and keep it in CI as a non-blocking job for one sprint.
4. **Shadow-parse.** In the existing service, run `adapter.fromApiList(body, ctx, 'skip-invalid')` alongside the old code path, report rejects, and still return the old DTOs. This surfaces real-world violations with zero user impact.
5. **Switch the repository.** When reports are clean, return domain models from the repository. Update consumers of the list: `deal.issuer_name` → `deal.issuerName`, and `new Date(...)` calls are deleted.
6. **Lock the boundary.** Enable the ESLint `no-restricted-imports` rule for `features/deals`, and make the contract job blocking.
7. **Repeat** for `GET /deals/{id}`, then `PUT …/termsheet` together with the form schema, then the other features.
8. **Finish.** Once no imports of `src/app/api` remain outside `*/data`, make the lint rule global and delete the shadow code.

---

## 13. Acceptance Criteria & Checklist

- [ ] No file outside `features/*/data` imports from `src/app/api` (lint passes).
- [ ] Every HTTP response passes through a Zod schema via an adapter in a repository; no `http.get<SomeDto>` exists, only `get<unknown>`.
- [ ] DTO types are `z.input`/`z.output`/`z.infer`; no hand-written DTO interfaces.
- [ ] No `as` assertion (other than `as const`) anywhere in `src/app`.
- [ ] Adapters inject no `HttpClient` and no stores; `map*` functions are exported and pure.
- [ ] Each adapter has tests for: valid DTO, missing optional value, unknown enum, malformed date, bad decimal, and (for bidirectional adapters) the `fromApi(toApi(x))` round trip. Adapter line coverage is 100 %.
- [ ] Unknown enum values render as `UNKNOWN` and emit exactly one warning.
- [ ] The list policy defaults to `fail-fast` in dev and `skip-invalid` in prod, and skipped rows are reported.
- [ ] Logs contain endpoint templates, correlationIds, issue paths and codes only.
- [ ] The term-sheet form, UI validation and `toApi` all use `TermsheetFormSchema`.
- [ ] Components and stores import neither `zod` nor `HttpErrorResponse`.
- [ ] No `[innerHTML]` or `bypassSecurityTrust*` is used with API-derived strings.
- [ ] The contract drift job is blocking in CI and also runs on a daily schedule.
- [ ] Experimental APIs (`httpResource`, Signal Forms) are marked and have a stable alternative in place.
- [ ] No NgModules, no constructor injection, no `*ngIf`/`*ngFor`; change detection is zoneless.

---

## 14. Anti-patterns & Trade-offs

### 14.1 Common mistakes

| Anti-pattern | Why it hurts | Instead |
|---|---|---|
| An adapter calls `HttpClient` | Mixes IO into the mapping and cannot be tested with fixtures | Repository fetches, adapter maps |
| Hand-written `interface DealDto` next to a schema | Two sources of truth that drift silently | `type DealDto = z.output<typeof DealDtoSchema>` |
| `const d = schema.parse(x) as Deal` | Discards the inferred type and hides mapping gaps | Map explicitly to `Deal` |
| `safeParse` inside a component or `computed` | Validation spreads across the UI and runs on every change-detection pass | Parse once in the repository |
| `{ ...dto, tradeDate: new Date(dto.trade_date) }` | Leaks snake_case and unknown keys into the domain | Field-by-field mapping |
| `z.enum([...])` for backend enums | A new backend value crashes the whole page | `enumWithFallback` → `UNKNOWN` |
| Cross-field `superRefine` assuming parsed types | Throws when a field had a non-aborting issue | Guard with `instanceof Date` |
| Logging `error.issues` messages or the body | PII and payload leakage | `toLogRecord()` |
| `http.get<DealDto>()` | A generic type is a cast, not a check | `get<unknown>()` + adapter |

### 14.2 When the Adapter pattern is overkill

- A prototype, or a backend-for-frontend you also own that already returns UI-shaped camelCase JSON with typed dates. A schema is still useful there; a separate mapping layer is not.
- Pass-through data that is rendered verbatim, such as a static CMS string. Validate it, but do not map it.
- One-off admin screens with no derived fields and no domain reuse.

### 14.3 Trade-offs accepted

- **More files per entity** (schema + model + adapter + spec). In return, renames and type changes stay contained.
- **Runtime parse cost** on every response, linear and measurable; see §11.1.
- **Hand-authored schemas** can lag the backend. The drift test bounds that lag to one CI run.
- **`number` for money** loses precision above 2^53 and with fractional cents. This is tracked as an open question in `SPEC.md`.

---

## Quick Reference

| Layer | File | Responsibility | Depends on |
|---|---|---|---|
| Contract | `core/adapters/adapter.ts` | `Adapter` interface, `ZodAdapter` base, list policy | `zod`, `AdapterError` |
| Error | `core/adapters/adapter-error.ts` | Typed contract violation + `toLogRecord()` | `zod` |
| Primitives | `core/adapters/zod-primitives.ts` | `isoDate`, `isoDateTime`, `decimalString`, `nullableWithDefault`, `enumWithFallback`, `isinCode`, `leiCode`, form inputs, `checkDateOrder` | `zod`, `identifiers`, `contract-warnings` |
| Identifiers | `core/adapters/identifiers.ts` | ISIN Luhn, LEI MOD 97-10 | — |
| Config | `core/adapters/adapter-config.ts` | `ADAPTER_CONFIG`, `CLOCK`, `provideAdapters()` | `@angular/core`, `ContractReporter` |
| Paging | `core/adapters/page.ts` | `PaginatedSchema<T>`, `adaptPage` | `Adapter` |
| DTO schema | `features/deals/data/schemas/*.schema.ts` | Wire shape → parsed DTO | primitives |
| Form schema | `features/deals/data/schemas/termsheet-form.schema.ts` | User input → `TermsheetDraft` fields | primitives |
| Model | `features/deals/data/models/*.model.ts` | Domain types, enum tuples | — |
| Adapter | `features/deals/data/adapters/*.adapter.ts` | DTO ↔ domain, derived fields | schema, model, `CLOCK` |
| ApiError | `core/http/api-error.{schema,adapter}.ts` | Error-body contract + fallback | `ZodAdapter` |
| Interceptor | `core/http/api-error.interceptor.ts` | `HttpErrorResponse` → `NetworkError` / `HttpApiError` | `ApiErrorAdapter`, `ENDPOINT` |
| Repository | `features/deals/data/deals.repository.ts` | HTTP + adapter + list policy (+ `httpResource` [EXPERIMENTAL]) | `HttpClient`, adapters, `ContractReporter` |
| Store | `features/deals/state/deals.store.ts` | `deals`, `selectedDeal`, `loading`, `error` signals | Repository, `toUiError` |
| UI error | `core/errors/ui-error.ts` | Any error → render-safe `UiError` | error classes |
| Reporter | `core/errors/contract-reporter.ts` | Log-safe telemetry choke point | `TELEMETRY_SINK` |
| Handler | `core/errors/app-error-handler.ts` | Dev: loud; prod: report | `ContractReporter` |
| Form bridge | `core/forms/zod-validator.ts` | Zod → `ValidatorFn`, issue → field message | `@angular/forms`, `zod` |
| Components | `features/deals/ui/*.component.ts` | Render domain models; submit drafts | Store, data barrel |
| Contract test | `contract/deals-api.contract.spec.ts` | OpenAPI ↔ Zod drift gate in CI | schemas, `openapi/deals-api.json` |
