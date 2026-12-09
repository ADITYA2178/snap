---
type: PII Log
title: "Smart Contract Orchestrator (SCO) — PII and Confidential Data Log"
description: "Findings during intake; values never reproduced"
resource: "plan:02-master-prd/Master_PRD.md"
tags: [pii, security]
timestamp: "2026-12-09"
snapct:
  status: proposed
  source_commit: "planned by snapct-intake"
  parent: ./prd/index.md
---

# PII and Confidential Data Log

| # | Type | Where |
|---|---|---|
| 1 | client organisation names (S&P Global, NTT Data) | Master_PRD.md title block, section 1.4 |
| 2 | internal infrastructure names (Artifactory registry, Okta tenant, Splunk) | Master_PRD.md sections 2.4, 3.5 |
| 3 | client-organisation-name (S&P Global, NTT Data) | plan:02-master-prd/Master_PRD.md header and section 1.4; Source_Inventory.md |
| 4 | demo and test account references (Okta test accounts, shared demo user); no values present | plan:02-master-prd/Master_PRD.md#m1-f11 and #25-dependencies |
| 5 | personal names: none found; PRD states discussion participants are not named (D-039) | plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09 |
| 6 | client organisation names (S&P Global, NTT Data) listed as personas by 1a | Master_PRD.md section 1.4; dropped from personas |
