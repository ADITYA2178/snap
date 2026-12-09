---
type: Verification Report
title: "[System Name] — Verification Report"
description: "Cross-document consistency check results for [System Name]'s context lake (engagement-internal, not handed off)"
resource: "[repo-relative or GitHub blob path to analyzed source tree]"
tags: [verification, consistency-check]
timestamp: "[Date]"
snapct:
  status: in-progress
  result: "[pass | issues-found]"
  source_commit: "[Commit hash]"
  parent: ../index.md
  documents_checked: "[list of concept-file paths checked]"
---

# Verification Report: [System Name]

## Summary

| Severity | Count | Status |
|----------|-------|--------|
| Critical | [N] | Must resolve before baseline |
| Warning | [N] | Should review |
| Info | [N] | Minor, can defer |

---

## Critical issues

<!-- These must be resolved before the context lake is considered baseline-ready. -->

[TODO — or "None found"]

<!-- Example:

| ID | Check | Finding | Files | Suggested resolution |
|----|-------|---------|-------|---------------------|
| CC-A03 | Persona consistency | Persona "Manager" is defined in `prd/personas/manager.md` but does not appear in `architecture/index.md` §9 (Security) or any endpoint's auth field | prd/personas/manager.md, architecture/index.md | Confirm: does the Manager persona exist in the codebase? If yes, add to architecture. If the PRD is wrong, remove the persona file. |
| CC-A05 | Constraint alignment | `prd/constraints.md` says "Max upload 10MB" but `architecture/deployment.md` §4 shows `MAX_UPLOAD_SIZE_MB=25` | prd/constraints.md, architecture/deployment.md | Which is correct? Update the wrong file. |

-->

---

## Warnings

<!-- Should be reviewed but don't block baseline. -->

[TODO — or "None found"]

<!-- Example:

| ID | Check | Finding | Files | Suggested resolution |
|----|-------|---------|-------|---------------------|
| CC-A01 | FR coverage | `features/audit.md` FR-34 "Admin can view audit logs" has no corresponding file under `api/endpoints/` | features/audit.md | Is this a UI feature that reads directly from DB? Or is there an undocumented endpoint? |
| CC-B01 | Service ↔ Deployment | "Report Worker" appears in `architecture/index.md` §5 but has no matching node in `architecture/deployment.md` §3 | architecture/index.md, architecture/deployment.md | Add Report Worker to the deployment diagram. |
| CC-B06 | Module coverage | Folder `src/modules/admin/` exists in `architecture/index.md` §3 but has no entry in `modules/index.md` | architecture/index.md, modules/index.md | Add admin module to the index, or confirm it's out of scope. |
| CC-C01 | Unresolved assumptions | 3 items in `prd/assumptions-log.md` still marked [Pending] | prd/assumptions-log.md | Review and resolve: A1, A2, A3 |

-->

---

## Info

<!-- Minor inconsistencies. Can be deferred. -->

[TODO — or "None found"]

<!-- Example:

| ID | Check | Finding | Files | Note |
|----|-------|---------|-------|------|
| CC-A06 | Orphan endpoints | `api/endpoints/get-health.md` and `api/endpoints/get-metrics.md` have no linked PRD requirement | api/endpoints/get-health.md, api/endpoints/get-metrics.md | Expected — these are infrastructure endpoints, not user features. |
| CC-B05 | Table ownership | Entity `data-model/entities/audit-log.md` is not assigned to any module in `modules/index.md` | data-model/entities/audit-log.md, modules/index.md | Likely a cross-cutting concern. Assign to "system" or "platform." |

-->

---

## Check execution log

<!-- Which checks ran and their results. -->

[TODO]

<!-- Example:

| Check | Description | Result | Findings |
|-------|------------|--------|----------|
| CC-A01 | Functional requirement coverage | 23/25 matched | 2 warnings |
| CC-A02 | Business rule traceability | 12/12 matched | 0 issues |
| CC-A03 | User role consistency | 2/3 matched | 1 critical |
| CC-A04 | Entity alignment | 6/6 matched | 0 issues |
| CC-A05 | System constraint alignment | 3/4 matched | 1 critical |
| CC-A06 | Orphan endpoints | 2 orphans | 2 info |
| CC-A07 | Orphan features | 2 unmatched | 2 warnings |
| CC-B01 | Service ↔ Deployment | 5/6 matched | 1 warning |
| CC-B02 | Entity ↔ ER diagram | 6/6 matched | 0 issues |
| CC-B03 | API ↔ Module flow | 25/25 matched | 0 issues |
| CC-B04 | Event consistency | 4/4 matched | 0 issues |
| CC-B05 | Database table ownership | 14/15 assigned | 1 info |
| CC-B06 | Module coverage | 5/6 matched | 1 warning |
| CC-B07 | Dependency ↔ Module docs | N/A (no module docs yet) | Skipped |
| CC-B08 | Env var completeness | Flagged for review | 0 issues |
| CC-C01 | Unresolved assumptions | 3 pending | 1 warning |
| CC-C02 | TODO markers | 0 remaining | 0 issues |
| CC-C03 | Stale references | All same commit | 0 issues |
| CC-C04 | Frontmatter/lake-index consistency | All concept files present with valid `type` | 0 issues |

-->
