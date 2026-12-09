# Step 08 — Write-Back: Folding Later-Phase Findings Into Earlier Documents

## Purpose

Every phase reads deeper than the last, so every phase finds things the earlier phases got wrong or
never saw. A module deep-dive discovers a business rule the PRD does not carry; an architecture task
finds three endpoints missing from a `[VERIFIED]` inventory; a verification pass contradicts a
requirement. Without a defined path, those findings have nowhere to go: step-03 does not mention
feeding anything back, and step-04 is explicitly read-only.

This step is that path. It collects candidate amendments as they are found, holds them until a
window where applying them is safe, and applies them in one batch with each change carrying its own
provenance.

**What this step changes:** any concept file an earlier phase produced — `prd/**`,
`architecture/**`, `data-model/**`, `api/**`, `assessment-report.md`.

**What this step does NOT change:** the module or verification documents that *found* the issue.
Those keep their own account; this step propagates it.

---

## When to run

| Trigger | Run? |
|---|---|
| A phase-3 module deep-dive contradicts or extends an earlier document | Record now, apply at the next window |
| A phase-2 task corrects a `[VERIFIED]` phase-1 artifact | Record now, apply at the next window |
| A batch of module tasks has completed | Yes — apply the accumulated register |
| Before `verify-1` (step-04) | Yes — apply everything outstanding first |
| Between `resolve.py --record` and `--apply` | **No. See Constraints.** |
| A finding belongs only in the module doc that found it | No — it is already where it belongs |

---

## Prerequisites

- `{output_root}/` exists with at least one earlier-phase document.
- A write-back register at `.snapct/write-back-register.md`, or this step creates one.

---

## Critical constraints

**1. Do not apply between `resolve.py --record` and `--apply`.**
`--apply` re-resolves each answer's target by finding a marker, not by the claim its id was minted
from. Any lake edit in between can silently rebind a recorded answer to whatever marker now sits
nearest. `--plan` catches it; nothing else warns.

The constraint is narrower than it sounds and it is checkable. Ids are `sha1(file | claim_text)`,
so an edit that does not touch a claim carrying an open marker cannot rebind anything. **Verify
rather than assume:** emit to a scratch path before and after, and diff the id sets.

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} \
  --emit-questions --questions /tmp/before.md
# ... apply the write-back ...
python3 snapct/tools/resolve.py --output-dir {output_root} \
  --emit-questions --questions /tmp/after.md
comm -23 <(grep -oE 'Q-[0-9a-f]{8}' /tmp/before.md | sort -u) \
         <(grep -oE 'Q-[0-9a-f]{8}' /tmp/after.md  | sort -u)
```

Anything printed is an orphaned question — an id the client may be holding that no longer resolves.
Stop and reconcile before continuing.

**2. Accumulate, do not drive-by.**
Five edits across five module tasks make it impossible to say afterwards what was verified when.
Record each finding as it is found; apply them together.

**3. Apply finding-first, never document-first.**
See Step 3. This is the single most common way a write-back goes wrong.

---

## Process

### Step 1: Record the finding when it is found

Append a row to `.snapct/write-back-register.md`. Create the file from this shape if absent:

```markdown
## WB-<n> — <one line saying what is wrong, not what was found>

| | |
|---|---|
| **Found by** | <task id, which agent, how it was verified> |
| **Affects** | <every document and section this belongs in> |
| **Status** | `pending` |

<What the lake currently says.>

<What the code says, with file:line for every claim.>

<Why it matters — what a reader would do differently.>
```

Three fields carry the weight:

- **Affects** is a *list of targets*, and Step 3 ticks them off individually. A finding that names
  two documents is not applied until both are written.
- **Found by** must say how it was verified, not just who found it. "mod-14 SA-B, verified by the
  orchestrator with `node --check`" is provenance; "mod-14" is not.
- **Status** is `pending`, `applied` (with a date), or `rejected` (with the reason it does not
  warrant a change). A finding that was investigated and dismissed is worth as much as one applied —
  it stops the next reader re-opening it.

Do not apply anything yet.

### Step 2: Open the window

Before applying, confirm the window is safe:

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --status
```

If it reports recorded-but-unapplied answers, **stop** — finish step-07b first, or wait. If it
reports open questions with nothing recorded, the window is open.

Emit the before-snapshot from Constraint 1 now.

### Step 3: Apply finding-first, ticking off each target

Take one register row. Write **every** document its **Affects** field names. Close the row. Then
take the next.

**Do not** open a document and write everything destined for it. That order is faster to edit and it
loses findings: a register is organised finding-first, so a document-first pass gives each
multi-target finding its first document and drops the rest, and a single status column cannot
represent the partial state — it rounds to `applied`.

This is not hypothetical. On the engagement this step was written from, a document-first batch left
two findings half-applied, and because their first target *had* been written, the lake contradicted
itself across two documents while the register reported the work done. `verify-1` would have found
it as a Phase 4 defect against a task marked complete.

As each target is written, note it in the row's status:

```
| **Status** | `applied` (2026-09-03) — assessment C7 and api/index.md written;
               the endpoint's own file completed in the same pass |
```

**Markdown trap:** a code fragment containing `||` inside a table cell splits the row on the double
pipe. Escape as `\|\|`. After writing any table row, verify the column count, splitting on pipes not
preceded by a backslash.

### Step 4: Verify the batch

Four checks, all cheap:

```bash
python3 snapct/tools/check_lake.py --output-dir {output_root}    # 0 critical
```

- **Every register row is `applied`, `rejected` or `closed`** — no `pending` left from this batch.
- **Every target named in an Affects field was actually touched.** Re-read them; do not trust the
  status you just wrote.
- **Link and table integrity** on every document written.
- **The id diff from Constraint 1** — zero orphans.

### Step 5: Record what happened

Append to `state-manifest.md` § audit log: which rows were applied, which documents changed, and any
count that moved (findings totals, endpoint counts). Quote figures from a command run **at the time
the entry is written** — a stale number beside a correct conclusion is how a later reader loses
confidence in both.

If the batch changed a client-facing document's subject matter, say so explicitly, and check whether
anything already sent to the client is now out of date.

---

## Anti-patterns

| Pattern | Why it fails |
|---|---|
| Applying a finding the moment it is found | Loses the ability to say what was verified when; risks the `--record`/`--apply` window |
| Document-first application | Drops every multi-target finding's second and third targets |
| One status per finding | Cannot represent "one of three targets written"; rounds up to `applied` |
| Trusting the status column over the lake | The status is what someone *meant* to do; only the file says what happened |
| Rewriting a claim to match a client's answer | That is [`step-07b-apply-answers.md`](./step-07b-apply-answers.md), which shows a diff and gates on approval. This step propagates what the **code** says |

---

## Output

- Updated earlier-phase concept files, each change carrying its provenance
- `.snapct/write-back-register.md` with every row resolved
- `state-manifest.md` § audit log, appended
- Zero orphaned question ids

---

# End of Step 08 — Write-Back
