---
type: Architecture Index
title: "[System Name] — Architecture"
description: "System overview, tech stack, service topology, and design patterns for [System Name]"
resource: "[repo-relative or GitHub blob path to analyzed source tree]"
tags: [architecture]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ../index.md
---

# Architecture: [System Name]

> **Freshness:** Last full scan [YYYY-MM-DD] (commit `[hash]`).
> Sections most prone to drift: module connectivity diagram (updated when new modules are added), service flow diagrams (updated when new async job types are introduced).
> Run SnapCT step-02 for major structural changes.

## Companion concept-directories

| Directory | Contains | Status |
|-----------|---------|--------|
| [`../data-model/`](../data-model/index.md) | Entities, database tables, ER diagram | [TODO] |
| [`../api/`](../api/index.md) | API endpoint inventory, sequence diagrams | [TODO] |
| [`./deployment.md`](./deployment.md) | Local dev setup, infrastructure, deployment diagram | [TODO] |
| [`./coding-conventions.md`](./coding-conventions.md) | AI-agent coding conventions | [TODO] |
| [`../modules/`](../modules/index.md) | Module list with per-module flow diagrams and deep-dives | [TODO] |

---

## 1. System overview

<!-- Agent: Fill first (Step 1.0). 2–3 paragraphs max.
  What is this system? Who uses it? What problem does it solve?
  What is the deployment model (monolith, microservices, serverless)?
-->

[TODO]

---

## 2. Tech stack and dependencies

<!-- Agent: Fill from SA-1. -->

[TODO]

<!-- Example:

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Language | TypeScript | 5.4 | Primary language |
| Framework | NestJS | 10.x | Backend framework |
| ORM | TypeORM | 0.3.x | Database access |
| Database | PostgreSQL | 15 | Primary data store |
| Cache | Redis | 7.x | Session and cache |
| Testing | Jest | 29.x | Unit and integration tests |

-->

---

## 3. Project folder structure

<!-- Agent: Fill from SA-1. Show 3 levels deep with purpose annotations. -->

[TODO]

---

## 4. High-level process flow

<!-- Agent: Fill from SA-2. Mermaid flowchart showing how a 
  typical request flows through the system end-to-end. -->

[TODO]

<!-- Example:

```mermaid
flowchart LR
    Client([Client]) --> Auth[Auth Middleware]
    Auth --> Controller[Controller]
    Controller --> Service[Service Layer]
    Service --> Repo[Repository]
    Repo --> DB[(Database)]
    Service --> Events[Event Bus]
    Events --> Consumer1[Notification Service]
    Events --> Consumer2[Inventory Service]
```

-->

---

## 5. Service connectivity diagram

<!-- Agent: Fill from SA-2 + SA-4. C4 Level 2 "Container diagram."
  Show every deployable unit and how they connect over the network.
  Label connections with PROTOCOL and PURPOSE.
  See ./deployment.md for WHERE these run (infrastructure).
-->

[TODO]

<!-- Example (microservices):

```mermaid
flowchart TB
    subgraph External
        Client([Web/Mobile Client])
        Stripe[Stripe API]
        SendGrid[SendGrid API]
    end
    subgraph Edge["Edge Layer"]
        CDN[CloudFront CDN]
        GW[API Gateway]
    end
    subgraph Services["Application Services"]
        BFF[BFF Service<br/><small>Node.js</small>]
        OrderSvc[Order Service<br/><small>Node.js</small>]
        PaymentSvc[Payment Service<br/><small>Node.js</small>]
        NotifSvc[Notification Service<br/><small>Python Lambda</small>]
    end
    subgraph Data["Data Layer"]
        DB[(PostgreSQL)]
        Cache[(Redis)]
        Queue[SQS]
    end
    Client -->|HTTPS| CDN -->|HTTPS| GW -->|HTTPS| BFF
    BFF -->|REST| OrderSvc
    BFF -->|REST| PaymentSvc
    OrderSvc -->|TCP| DB
    OrderSvc -->|TCP| Cache
    PaymentSvc -->|HTTPS| Stripe
    OrderSvc -.->|event| Queue -.->|event| NotifSvc
    NotifSvc -->|HTTPS| SendGrid
```

-->

---

## 6. System-level module data flow

<!-- Agent: Fill from SA-2. Mermaid diagram showing how data moves 
  between modules. Show both synchronous calls and async events. -->

[TODO]

---

## 7. User-centric data flow

<!-- Agent: Fill from ../prd/product-journeys/*.md and section 3 of ../features/*.md.
  For each journey documented there, add a Mermaid sequence or data-flow diagram.
  Group by persona if journey count > 8. Use journey IDs (UJ-N) as section headings. -->

[TODO]

---

## 8. Third-party dependencies

<!-- Agent: Fill from SA-1. -->

[TODO]

<!-- Example:

| Category | Dependency | Version | Purpose | Critical? |
|----------|-----------|---------|---------|-----------|
| Payment | Stripe SDK | 14.x | Payment processing | Yes |
| Email | SendGrid | 7.x | Transactional emails | Yes |
| Storage | AWS S3 SDK | 3.x | File uploads | No |

-->

---

## 9. Security and authentication model

<!-- Agent: Fill from SA-4. Authentication mechanism, authorization model,
  security measures. -->

[TODO]

---

## 10. Design patterns

<!-- Agent: SUMMARY ONLY. The design-pattern concept file is `./patterns.md`
  (`design-patterns.template.md`, type: Design Pattern Set) — fill that from SA-3, then
  put a one-line-per-pattern summary here and link to it. Do not duplicate the detail. -->

[TODO]

<!-- Example:

The system's recurring patterns are documented in [patterns.md](./patterns.md).

| Pattern | Where used | Purpose |
|---------|-----------|---------|
| Repository | All modules | Abstracts data access from business logic |
| Service Layer | All modules | Encapsulates business logic |
| Domain Events | Orders → Inventory | Decouples modules via async events |

See [patterns.md](./patterns.md) for where each holds, where it does not, and what that
means for writing new code here.

-->

---

## Appendix: Files analyzed

<!-- Agent: Auto-populated during analysis. -->

[TODO]
