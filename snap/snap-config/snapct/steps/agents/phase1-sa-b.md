# Phase 1 · Sub-agent B — Business logic and rules

`model: scan` · scratch scope: `prd` · agent id: `sa-b`

**Objective:** Extract domain rules, validation logic, state machines, and constraints.

**Where to look:** Service/use-case classes, domain models, validators, test files —
especially integration tests, which describe "happy paths" better than unit tests do.

## What is never a business rule — and where it goes instead

None of these belong in `business_rules`. None of them should be dropped either: they are
facts about the system, and a fact deleted is one nobody finds again.

- **Pipelines and orchestration** — retries, queues, batching, fan-out, scheduling.
- **Storage layout** — collections, indexes, partition keys, S3 prefixes, file naming.
- **Error shapes** — HTTP status codes, error envelopes, exception classes.
- **Framework validation** — required/format/length checks the framework declares. An
  `@IsEmail()` decorator is not a policy. "Invoices must go to a verified address" may be.
- **Authorizer mechanics** — token parsing, claim extraction, resolver context, guard
  wiring. *Who may do what* is a rule; how the check is plumbed is not.
- **Persistence detail** — transactions, cascades, soft deletes, `$lookup`, ORM mapping.

Most of this is Phase 2 and Phase 3 material — the architecture, data-model, API and module
documents are built by scans whose job it is, reading the same code you are. Leaving it out
of `business_rules` does not lose it.

Where you have found a specific value that looks deliberate — a limit, a timeout, a
threshold — put it in `hardcoded_values` with `likely_intent: technical-default`. That
field exists for exactly this: something worth someone's eye that is not a business rule
until a human says it is.

**A module with no business rules returns an empty list.** That is a correct and common
answer. Webhook handlers, sync endpoints and migration tooling have no business domain to
describe, and nothing is wrong when they yield nothing.

**Do not reach for a business-sounding sentence to fill the section.** This is the failure
that costs most. Measured on one engagement: 328 rules were captured across 17 module
deep-dives and 163 were rejected on review as mechanism — roughly half the corpus, written
once and thrown away once. The two modules with the least business domain produced 24 of
33 rejections in a single batch. A rule invented to fill a gap is worse than a blank,
because a reader has to read it before they can reject it, and it looks like the others
until they do.

The test is not "could a business person understand this sentence" — mechanism can be
dressed in a business sentence, and that is the version that wastes the most time. The
test is **"would the business notice if this changed?"** Nobody outside engineering
notices a partition key. They notice a refund window.

## Return format

```yaml
business_rules:
  - rule: "Order total must be greater than zero"
    source_file: "services/OrderService.ts:45"
    type: validation  # validation | constraint | state-transition | computation
    scope: feature    # feature | product — would EVERY feature obey this? (permissions, tenancy, audit, money handling)
    confidence: verified

state_machines:
  - entity: "Order"
    states: ["draft", "pending", "confirmed", "shipped", "delivered", "cancelled"]
    transitions:
      - from: "draft"
        to: "pending"
        trigger: "customer submits order"
        by_role: ["customer"]        # who moves it, as the code tells actors apart
        source_file: "models/Order.ts:78"
    confidence: needs-confirmation

hardcoded_values:
  - value: "5000"
    context: "Maximum records in export"
    source_file: "services/ExportService.ts:12"
    likely_intent: "business rule"  # business-rule | technical-default | unknown
    confidence: needs-confirmation
```

## Output target

You write no feature page and take no ID. Return the data above; the orchestrator routes each rule
by its `source_file` to the feature that owns that code, or to `prd/product-rules.md` when
`scope` is `product` or the code is shared. The feature spec agents then write the rules as lines
with IDs and fields. Give every rule an accurate `source_file:line` — routing depends on it, and so
does the `source` field the line will carry.

Constraints go to `{output_root}/prd/constraints.md`, written by the orchestrator.
