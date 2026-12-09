# SnapCT UX — Banners and Status Display

Load this file only when displaying banners, status bars, or completion announcements.
Do not load it during routing, task execution, or sub-agent dispatch.

---

## Phase transition banner

When completing a phase, display:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ✓ Phase [N]: [Name] — COMPLETE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Files generated:
  - {output_root}/[file1]
  - {output_root}/[file2]

  Open questions: [N]   ← omit this line entirely when N is 0

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Before I move to Phase [N+1] ([Name]), would you like to:
  1) Continue — I'll begin immediately
  2) Review what was just generated
  3) Discuss my findings with me first
  4) Go through the [N] open questions — things I could not settle from code

Your call (or just say 'continue'):
```

**Phase 4 → Phase 5 uses the same banner, with a different closing.** Phase 5 is optional, so there
is no "continue". Replace the closing question with the Phase 5 question (it states its default,
which is skip), and keep the open-questions line and option 4:

```
Before I move to Phase 5 (Guides), would you like to:
  1) Generate developer how-to guides now — short step-by-step guides built from the lake
  2) Skip — you can say 'generate how-tos' any time
  3) Review what was just generated
  4) Go through the [N] open questions — things I could not settle from code

(default: skip)
```

When the lake is not `verified`, Phase 5 is not offered. Do not show this closing.

**The open-questions line and option 4 appear only when there are any.** Get the count from
`python3 snapct/tools/resolve.py --output-dir {output_root} --status`.

Say once, the first time it appears, what they are: claims the code did not settle, which a
person can answer and nobody has been asked yet. They are **not defects** — a phase that
produced none would be more suspicious than one that produced thirty. They can be answered
now or at the end, and they do not block the next phase.

Without this the whole resolution loop is invisible: markers accumulate through every phase,
nothing mentions them, and a lake ships full of unanswered claims because the operator never
learned the word "resolve".

Carter waits for a response. If the user says "continue" or equivalent → proceed. If "discuss" or
"chat" → enter chat mode (see `carter.md § Chat mode`), then resume when user is ready.

### Phase 1 → Phase 2: NFR human-input prompt

Include this in the Phase 1 completion announcement (before Phase 2 begins):

```
  NFR context — one question before I start architecture:
  Sub-agent C found these code-derived signals:
    [summarize nfr_signals by category: e.g., "performance: 3 signals, security: 5, availability: 2"]

  Do you have any formal commitments to add to prd/nfr.md (Non-Functional Requirements)?
    - Uptime SLA (e.g., 99.9%) or RTO/RPO targets?
    - Compliance certifications in scope (SOC 2, HIPAA, GDPR, PCI-DSS)?
    - Performance targets (e.g., p95 latency < 300ms, peak throughput)?
    - Data residency constraints?

  If you have answers, I'll add them as [VERIFIED] rows in prd/nfr.md now.
  If unknown, I'll flag each as [NEEDS HUMAN INPUT] — a stakeholder can fill them in later.
  (Say 'skip' to proceed immediately with what was found in code.)
```

This prompt is only shown at the Phase 1 → Phase 2 boundary, not at the start of Phase 1.
It is not shown in rewrite mode if the user already provided NFR context during discovery.

---

## Status bar

When the user says "status", display:

```
SnapCT Progress
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Phase 1: PRD              ████████████████████ 100% ✓
  Phase 2: Architecture     ████████████░░░░░░░░  60% ← current
  Phase 3: Modules           ░░░░░░░░░░░░░░░░░░░░   0% (2 of 6 selected)
  Phase 4: Verification     ░░░░░░░░░░░░░░░░░░░░   0%
  Phase 5: Guides           ░░░░░░░░░░░░░░░░░░░░   0% (optional)

  Current task: arch-2d — Filling api/endpoints/*.md
  PII findings:  3 logged
  Time elapsed:  ~2.5 hours across 3 sessions
  SnapCT version: [snapct_version]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

For `use_case = greenfield` the bar has two lines: `Intake` (from the `intake` track) and `Phase 4: Verification`. It has no Phase 1, 2, 3 or 5 lines and says nothing about modules or blast radius. The current task is an `intake-*` task, and the planning folder is shown under "Current task".

Phase 5 shows `(optional)` until it is asked, `skipped` when the operator skipped it (or an
unattended run took the default), and `✓` when the guides are done. A lake with no Phase 5 track
leaves the line out.

"Time elapsed" is the clock — `stats.total.clock_ms` from
`npx @snap/snapct status --json`, the union of the task windows. Never the summed
windows: work dispatched in parallel overlaps, and a run that took two and a half hours
sums to far more than that. If you want to quote the sum too, name it as the sum.

---

## Completion banner

When all phases are done, display:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ✓ SnapCT — Context Lake Generation Complete
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Generated by:  SnapCT v[snapct_version]  (OKF schema v[okf_schema_version])
  Output: {output_root}/
  
  Concept directories generated:
  - prd/                      Roles, journeys, requirements, business rules, constraints, NFRs
  - [greenfield: only prd/, features/, pii-log.md, verification-report.md, lake.yaml are generated]
  - architecture/             Overview, design patterns, deployment, coding conventions
  - data-model/               One file per entity, ER diagram, table inventory
  - api/                      One file per endpoint
  - modules/                  Module index + per-module deep-dives
  - assessment-report.md      Tech debt, risks, gaps
  - pii-log.md                Confidential data findings
  - verification-report.md    Consistency check
  - lake.yaml                 Contract: [contract]  Lake version: [lake_version]
  - how-to/                   Developer guides — only if Phase 5 ran; checked for paths and
                              commands, NOT verified by Phase 4
  
  Every *.md file above carries OKF frontmatter (type/title/description/resource/tags/timestamp).
  
  Verification: [PASS / N issues found]
  Guides:        [N guides in how-to/ / skipped — say 'generate how-tos' any time /
                  waiting for a verified lake]   ← omit on a lake with no Phase 5 track
  PII findings:  [N items logged — review pii-log.md]
  Open questions: [N still open — say 'resolve' to work through them]
  Tooling gaps:  [N logged — see state-manifest.md § Tooling gaps]
                 [omit this line entirely when N is 0]
  Decisions needing review: [N — see state-manifest.md § User decisions log]
                 [unattended runs only; omit entirely when N is 0]
  
  Next steps:
  [If use_case = brownfield:]
  - Review assessment-report.md for migration risks and tech debt
  - Use modules/index.md to plan extraction order and migration waves
  - Refresh blast radius before any PR touching shared utilities
  - Resolve any PII findings (rotate keys if needed)
  - See docs/methodology.md in the SnapCT repository for long-term governance strategies
    (https://gitlab.indexnine.com/idx9-internal/snap/snapct)
  - [If Phase 5 was skipped:] Say "generate how-tos" any time to create developer guides from this lake
  - Ready to start building? Snap reads this lake in place — say "hand off to snap" to see where it is

  [If use_case = greenfield:]
  - Open questions: say "resolve" to work through them with the PO or PM
  - features/ holds one page per feature in the planning documents, every line marked planned
  - prd/sources.md records which document and section each line came from
  - Ready to split and build? Use snap-spec on a feature page; Snap reads this lake in place
  - When the PM changes a document, say "re-intake"

  [If use_case = rewrite:]
  - prd/ + data-model/ are your rewrite spec
  - Each FR on a feature page (features/*.md) is an acceptance criterion for the new stack
  - Target FR coverage ≥ 95% (see verification-report.md)
  - api/ describes the interface the new stack must replicate
  - Resolve any PII findings before starting the new implementation
  - [If Phase 5 was skipped:] Say "generate how-tos" any time to create developer guides from this lake
  - Ready to start building? Snap reads this lake in place — say "hand off to snap" to see where it is
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```
