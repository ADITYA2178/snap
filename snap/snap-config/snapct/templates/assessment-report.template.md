---
type: Assessment Report
title: "[System Name] — Codebase Assessment Report"
description: "Tech debt, risk, and migration-impact findings for [System Name] (engagement-internal, not handed off)"
resource: "[repo-relative or GitHub blob path to analyzed source tree]"
tags: [assessment, migration-risk]
timestamp: "[Date]"
snapct:
  status: in-progress
  assessed_by: AI-assisted analysis
  reviewed_by: "[Human reviewer or pending]"
  source_commit: "[Commit hash]"
  parent: ../index.md
---

# Codebase Assessment Report: [System Name]

---

## Summary

| Metric | Value |
|--------|-------|
| Total findings | [N] |
| Critical | [N] |
| High | [N] |
| Medium | [N] |
| Low | [N] |
| Estimated migration impact | [Brief: e.g., "3 critical coupling points, 2 security issues to resolve before extraction"] |

---

## Critical findings

<!-- Blocks migration or poses immediate risk. Must resolve before proceeding. -->

[TODO]

<!-- Example:

| # | Category | Finding | File(s) | Migration impact |
|---|----------|---------|---------|-----------------|
| C1 | Shared data | `users` table directly queried by 4 modules (Orders, Payments, Notifications, Reports) | Multiple service files | Cannot extract any module as a service without first creating a Users API |
| C2 | Security | Stripe live API key hardcoded in source (logged in pii-log.md) | `config/payments.ts:12` | Must rotate before any code leaves the current environment |
| C3 | Tight coupling | OrderService directly instantiates PaymentService (no DI) | `services/order.ts:23` | Must introduce dependency injection before service extraction |

-->

---

## High findings

<!-- Complicates migration significantly. Should resolve during migration. -->

[TODO]

---

## Medium findings

<!-- Should address during migration but not blocking. -->

[TODO]

---

## Low findings

<!-- Nice to fix. Can defer. -->

[TODO]

---

## Migration impact summary

<!-- 3–5 bullet points summarizing how these findings affect migration planning. -->

[TODO]

<!-- Example:

- **Shared database is the #1 blocker.** 5 tables are accessed by multiple modules. The `users` and `products` tables alone account for 14 cross-module direct reads. Recommend creating read APIs for these before extracting any module.
- **No event contracts exist.** Cross-module communication uses direct function calls, not events. Migration to services requires introducing an event bus and defining event schemas — budget 2–3 weeks for this foundation work.
- **Security must be addressed first.** 2 hardcoded secrets and 3 endpoints missing auth checks. These must be remediated before any code is deployed to a new environment.
- **Inconsistent patterns add friction.** 3 different error handling approaches and 2 different data access patterns across modules. Standardize during migration to avoid carrying inconsistencies into the new architecture.
- **Test coverage gaps in critical paths.** Payment processing and order lifecycle have <40% coverage. Add tests before refactoring to catch regressions.

-->

---

## Remediation roadmap (30/60/90 days)

<!-- Agent: bucket every Critical/High/Medium/Low finding above by severity AND
  effort — severity alone isn't enough; a trivial Low finding (one-line config fix)
  can belong in the 30-day bucket while a Critical needing a multi-week dependency
  migration might not land until 90. Classify each finding's effort first:
    - Quick    — config/flag change, secret rotation, a dependency bump with no
                 major-version jump, a single-call-site code fix
    - Moderate — a code-logic fix touching a small number of call sites (injection
                 sanitization, parameterized queries, auth checks), a dependency
                 upgrade crossing a minor version boundary
    - Major    — a framework major-version upgrade, an architectural/structural fix
                 (e.g. a Critical finding's shared-database coupling), an
                 infrastructure/IaC change needing cross-team coordination
  Then look up the bucket from severity × effort — Critical+Major still lands in 60,
  not 90, since Critical findings block migration and can't be left to drift:

  | Effort \ Severity | Critical | High | Medium | Low |
  |--------------------|----------|------|--------|-----|
  | Quick              | 30 days  | 30 days | 30 days | 30 days |
  | Moderate           | 30 days  | 60 days | 60 days | 90 days |
  | Major              | 60 days  | 90 days | 90 days | 90 days |

  List findings by their own ID (C1, H2, ...) so this stays a pointer to the tables
  above, not a duplicate copy of their content. -->

[TODO]

<!-- Example:

**30 days — quick wins + anything blocking:**
- C2: Rotate hardcoded Stripe key (Quick — config change)
- H3: Disable framework debug mode in production config (Quick)

**60 days — remaining structural/dependency work:**
- C1: Create a Users read API before any module extraction (Major, but Critical — fast-tracked)
- M2: Upgrade ORM to parameterize the 3 raw SQL call sites flagged above (Moderate)

**90 days — larger migrations:**
- H1: Major-version framework upgrade to resolve 6 bundled CVEs (Major)
- L4: Standardize the 2 divergent error-handling patterns across modules (Major — cross-module, low urgency)

-->

<!--
  Completion marker — do NOT include this line when first creating the file from
  this template. Append it as the very last line ONLY after every section
  (Summary through Remediation roadmap) is filled:

      <!-- snapct:assessment-report complete -\->

  This marker is a resume checkpoint — keep the string verbatim
  when it runs against a lake, so keep the string verbatim;
  a file present without it reads as a mid-compose interruption. (The "-\->"
  above is escaped so this reminder doesn't close early — the real marker ends
  with a normal "-->".)
-->
