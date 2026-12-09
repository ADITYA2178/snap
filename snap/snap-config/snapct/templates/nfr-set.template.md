---
type: NFR Set
title: "[System Name] — Non-Functional Requirements"
description: "Performance, availability, security, scalability, observability, and data-retention requirements for [System Name]"
resource: "[repo-relative or GitHub blob path to config source]"
tags: [nfr, prd]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# Non-Functional Requirements: [System Name]

<!--
  Agent: Populate §1–6 from Sub-agent C's NFR signals (code-derived rows)
  and flag every item that cannot be determined from code using the
  [NEEDS HUMAN INPUT] CALLOUT format — not a table row.

  Two tracks:
  1. Code-derived: timeout values, rate limits, retry policies, session TTLs,
     connection pool sizes, encryption configs, health checks, logging levels,
     concurrency limits, cache TTL values. Tag [VERIFIED] or [NEEDS CONFIRMATION].
  2. Human-input required: SLA commitments, p95 latency targets, concurrent-user
     targets, compliance certifications (SOC2/HIPAA/GDPR/PCI-DSS), RPO/RTO,
     data residency, accessibility level (WCAG), pen-test frequency, data
     retention periods, multi-region requirements. Use the CALLOUT format below.

  CALLOUT format (mandatory for all human-input NFRs — do not reduce to a table row):

  > **⚠ NEEDS HUMAN INPUT — [Category]**
  > Carter found no [X] configured in code. A [role] must answer:
  > - **Q1:** [Specific question with example values]
  > - **Q2:** [Specific question with example values]
  > Assign to: [product owner / solution architect / infrastructure lead / legal/compliance]
-->

## 1. Performance

[TODO]

<!-- Example:

| ID | NFR | Code evidence | Confidence |
|----|-----|---------------|------------|
| NFR-1.1 | HTTP timeout: 30s (payment calls) | `services/PaymentService.ts:45` | [VERIFIED] |
| NFR-1.2 | HTTP timeout: 10s (email calls) | `services/EmailService.ts:12` | [VERIFIED] |
| NFR-1.3 | DB connection pool: max 20 connections | `config/database.ts:8` | [VERIFIED] |

> **⚠ NEEDS HUMAN INPUT — Performance targets**
> No performance targets are configured in code. A product owner or architect must answer:
> - **Q1:** What is the target API response time? (e.g., p95 < 300ms)
> - **Q2:** What is the peak concurrent-user target? (e.g., 1,000 concurrent sessions)
> - **Q3:** What is the target throughput? (e.g., 500 requests/second at peak)
> Assign to: product owner or solution architect.

-->

---

## 2. Availability and reliability

[TODO]

<!-- Example:

| ID | NFR | Code evidence | Confidence |
|----|-----|---------------|------------|
| NFR-2.1 | HTTP retry policy: 3 attempts, exponential backoff | `utils/httpClient.ts:34` | [VERIFIED] |
| NFR-2.2 | Health check endpoint: `GET /health` | `controllers/HealthController.ts` | [VERIFIED] |

> **⚠ NEEDS HUMAN INPUT — Availability targets**
> The following cannot be determined from code:
> - **Q1:** What is the uptime SLA commitment? (e.g., 99.9% = 8.7h downtime/year; 99.99% = 52min/year)
> - **Q2:** What is the Recovery Time Objective (RTO)? (max time to restore service after outage)
> - **Q3:** What is the Recovery Point Objective (RPO)? (max acceptable data loss window)
> - **Q4:** Is a hot-standby / multi-AZ deployment required?
> Assign to: infrastructure lead or CTO.

-->

---

## 3. Security and compliance

[TODO]

<!-- Example:

| ID | NFR | Code evidence | Confidence |
|----|-----|---------------|------------|
| NFR-3.1 | Password hashing: bcrypt, cost factor 12 | `services/AuthService.ts:23` | [VERIFIED] |
| NFR-3.2 | JWT expiry: 7 days | `config/auth.ts:8` | [VERIFIED] |
| NFR-3.3 | HTTPS enforced (HSTS header present) | `middleware/security.ts:15` | [VERIFIED] |
| NFR-3.4 | Audit log written on all state transitions | `services/AuditService.ts` | [VERIFIED] |

> **⚠ NEEDS HUMAN INPUT — Compliance obligations**
> Compliance certifications and legal obligations cannot be inferred from code:
> - **Q1:** Is this system in scope for any compliance framework? (SOC 2, ISO 27001, HIPAA, PCI-DSS, GDPR, other)
> - **Q2:** Are there data residency requirements? (e.g., EU data must stay in EU)
> - **Q3:** Is there a mandatory pen-test or security audit cadence?
> - **Q4:** What is the required retention period for audit logs?
> Assign to: legal / compliance officer or CISO.

-->

---

## 4. Scalability

[TODO]

<!-- Example:

| ID | NFR | Code evidence | Confidence |
|----|-----|---------------|------------|
| NFR-4.1 | Application is stateless (sessions in Redis, not in-process) | `config/session.ts:5` | [VERIFIED] — enables horizontal scaling |
| NFR-4.2 | Queue concurrency: 5 workers per job type | `config/queue.ts:12` | [VERIFIED] |

> **⚠ NEEDS HUMAN INPUT — Scalability targets**
> Growth targets and scaling requirements cannot be determined from code:
> - **Q1:** What is the expected user/traffic growth over the next 12 months?
> - **Q2:** Is auto-scaling required contractually or by architecture decision?
> - **Q3:** Are there multi-region or geographic distribution requirements?
> Assign to: product owner and infrastructure lead.

-->

---

## 5. Observability

[TODO]

<!-- Example:

| ID | NFR | Code evidence | Confidence |
|----|-----|---------------|------------|
| NFR-5.1 | Logging: Winston, level `info` in production | `config/logger.ts:5` | [VERIFIED] |
| NFR-5.2 | APM: Datadog agent instrumented | `config/datadog.ts` | [VERIFIED] |
| NFR-5.3 | Distributed tracing: not detected | — | [ASSUMED] — may be handled at infrastructure layer |

> **⚠ NEEDS HUMAN INPUT — Observability requirements**
> Alerting policies and SLO definitions cannot be inferred from code:
> - **Q1:** Are there defined SLI/SLOs? (e.g., error rate < 0.1%, latency p99 < 1s)
> - **Q2:** Who is on-call and what is the escalation policy?
> - **Q3:** What is the required log retention period?
> Assign to: infrastructure lead or SRE team.

-->

---

## 6. Data retention and privacy

[TODO]

<!-- Example:

| ID | NFR | Code evidence | Confidence |
|----|-----|---------------|------------|
| NFR-6.1 | Soft-delete pattern used on User, Order entities | `models/User.ts:12`, `models/Order.ts:34` | [VERIFIED] |
| NFR-6.2 | Scheduled cleanup job: deletes soft-deleted records after 90 days | `jobs/cleanup.ts` | [VERIFIED] |

> **⚠ NEEDS HUMAN INPUT — Data retention policy**
> Retention periods and privacy obligations require a business/legal decision:
> - **Q1:** What is the required retention period per data type? (user PII, financial records, audit logs, session data)
> - **Q2:** Is right-to-erasure (GDPR Article 17) required? If so, what is the SLA for processing deletion requests?
> - **Q3:** Is data anonymization required at any retention milestone?
> Assign to: legal / compliance officer or DPO.

-->
