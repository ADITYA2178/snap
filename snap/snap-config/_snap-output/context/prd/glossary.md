---
type: Glossary
title: "Glossary"
description: "Terms used in the planning documents"
resource: "plan:02-master-prd/Master_PRD.md"
tags: [glossary, prd]
timestamp: "2026-12-09"
snapct:
  status: proposed
  source_commit: "planned by snapct-intake"
  parent: ./index.md
---

# Glossary

| Term | Definition | Source |
|---|---|---|
| BDT | Bond data taxonomy (Termsheet validation/normalization panel). | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| B&D | Bill & Deliver (Bank / agent), holder of the inventory wallet. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| DvP / DVD | Delivery-versus-payment / delivery-versus-delivery (T-REX DVD Transfer Manager). | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| EOA | Externally owned account (wallet). | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| ERC-3643 / T-REX | Permissioned token standard and its reference implementation. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| Five capabilities | Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| Identity Registry / ONCHAINID | On-chain identity and eligibility claim registry for ERC-3643. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| KMS | AWS Key Management Service. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| POV | Proof of value. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| SCO | Smart Contract Orchestrator. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| SSE | Server-sent events. | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| Whitelist (eligibility registry) | User-facing term for the investor eligibility set, implemented by the ERC-3643 Identity Registry/ONCHAINID (D-018). | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| Decision log | PRD section 10.2: confirmed decisions D-001..D-042 (formerly open questions OQ-001..OQ-037). | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| SNS/SQS | AWS Simple Notification Service / Simple Queue Service, the api-to-worker signalling queue (D-015). | `plan:02-master-prd/Master_PRD.md#appendix-a--glossary` |
| SCO-FR-nn | Source-document architecture requirement (document 02, FR-0..FR-19), distinct from this PRD's FR-nnn. | `plan:02-master-prd/Master_PRD.md#how-to-read-this-document` |
| Baselined | Feature taken from a finalized workbook without reinterpretation. | `plan:02-master-prd/Master_PRD.md#how-to-read-this-document` |
| Derived | Feature assembled from Scope Report, architecture/readiness documents, WBS and discussions log. | `plan:02-master-prd/Master_PRD.md#how-to-read-this-document` |
| api role / worker role | Two runtime roles of one Spring Boot image. api records intent and cannot sign; worker is the only signer, indexer and audit appender. | `plan:02-master-prd/Master_PRD.md#32-high-level-functional-architecture` |
| Signing key | One AWS KMS key in the POV (D-016). Signing policy limits each request to its allowed contract and function. | `plan:02-master-prd/Master_PRD.md#42-on-chain--system-actors-confirmed` |
| B&D wallet | Receives minted supply. Starts each trade behind a settlement-party signer interface. | `plan:02-master-prd/Master_PRD.md#42-on-chain--system-actors-confirmed` |
| Investor EOA | Approves cash and accepts trades from own wallet. Platform never moves investor cash without on-chain approval. | `plan:02-master-prd/Master_PRD.md#42-on-chain--system-actors-confirmed` |
