# Step 07b — Apply answers to the lake

## Goal

Take the answers recorded in `prd/open-questions.md` and write them into the
concept files: the claim updated, the marker replaced with a confirmation that
carries its own provenance, and every *other* place the answer reaches either
updated or explicitly listed as untouched.

This is the only step in SnapCT that rewrites a finished concept file on the
strength of something a human said rather than something the code says. It is
therefore the most dangerous step in the system, and it is built to be
interruptible at every point.

Runs after step-07 has recorded at least one answer.

---

## The rule this step exists to enforce

**Nothing is written before a human has seen the diff.**

A wrong answer propagated silently across a dozen requirement files is far worse
than an open question. An open question is visible and someone will chase it; a
confidently wrong requirement is invisible and someone will build on it.

---

## Two kinds of reach, and only one of them is mechanical

**Textual reach** — the marker itself, and other lines carrying the same marker
that quote the same claim. `resolve.py --plan` computes this exactly. It is
certain, and it is written.

**Semantic reach** — "this answer means that requirement is now wrong", "these 62
entry points no longer exist", "that whole group becomes a stub". No script can
see this. It needs a reader who understands what the answer *means*.

The second is where the work is. An answer of "the legacy services are dead" does
not change a tag; it removes entry points from an inventory, reduces a
requirements group to a stub, changes a total, and retires a finding.

---

## Process

### Step 1: Plan the textual changes (script)

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --plan --commit <source_commit>
```

In a lake with no source commit, leave `--commit` out, or pass `--commit plan-<plan_revision>`.

Reports, per answer: the exact line before and after, and any related lines found
mechanically — which are **reported and not changed**.

Two outcomes need reading, not skimming:

- **`[skip] … the marker is no longer at …`** — the lake moved while the question
  was out for answer. Someone resolved it another way, or the file was rewritten.
  Do not force it. Show the user and ask whether the answer still applies.
- **`[problem] …`** from the answer file — an answer with no attribution, or one
  whose metadata was edited away. These need a reply to whoever sent the file, not
  a shrug.

### Step 2: Establish semantic reach `[model: scan]`

For each answer, dispatch a **scan-type sub-agent** — `dispatch.scan_model`, the
same tier as Phase 1's Sub-agents A/B/C — to find every place in the lake that
*depends on* the answered claim.

This is read-and-report with no judgement, which is exactly what the scan tier is
for: the sub-agent greps the lake for the operation names, FR ids, service names
and counts that appear in the claim, and returns `file:line` plus the surrounding
sentence for each hit. It decides nothing.

Dispatch it per `SNAPCT.md` → Dispatch prompt assembly: shared preamble verbatim,
then the agent file, then the volatile tail carrying the answer, the claim, and
the lake slice to search. Shard by concept directory if the lake is large.

**Return format:**

```yaml
dependent_sites:
  - file: "features/x.md"
    line: 42
    text: "the sentence as it currently reads"
    why: "cites the operation the answer concerns"
```

The sub-agent never proposes an edit. Finding is scanning; deciding is synthesis.

### Step 3: Decide what each site should say `[model: main]`

**Start with the claim the question came from.** `resolve.py --plan` swaps the marker
and nothing else — it leaves the sentence exactly as it was, because judging whether a
sentence is still true is reading, not string replacement. So when an answer *refutes*
its claim, applying it alone produces the worst artefact this step can make: a false
statement carrying `[CONFIRMED — <name>, measured]`. That is strictly worse than the
`[NEEDS CONFIRMATION]` it replaced, which at least admitted doubt.

Read the answer against the claim before applying anything:

- **The answer agrees** → apply as planned. The marker becomes a confirmation and the
  sentence stands.
- **The answer contradicts, corrects or narrows it** → **rewrite the sentence** to say
  what is now known, and let the confirmation stamp travel with the corrected text. The
  stamp records *who said so and how they know* — never *that the original wording was
  right*.
- **The answer makes the claim moot** → treat it as a removal, and follow the removal
  path in Step 4, which is called out separately and always.

`--plan` prints the answer directly above the before/after line so this comparison is in
front of you. It cannot make the judgement — both sides of that diff say the same wrong
thing when an answer refutes a claim, which is exactly why a person reads it.

Then, for each site the sub-agent returned, decide — on the main model, because this is
synthesis — whether the answer:

- **confirms** it (the claim stands, the marker becomes a confirmation),
- **corrects** it (the claim is wrong and must be rewritten),
- **removes** it (the thing described does not exist), or
- **does not touch it** (the sub-agent found a coincidence).

Write the replacement text for the first three. Keep requirements reading as
behaviour, not as a restated answer: "A dispatcher can move a job between
branches" survives an answer about repricing; it does not become "Finance
confirmed that repricing does not occur."

### Step 4: Show the whole diff, then write

Present every change together — textual and semantic — before writing any of it.

```
Output to user:
"Answer from [who] ([strength], [date]) settles [question].

 Direct changes ([N]):
   features/x.md:42
     - [the line as it reads now]
     + [the line as it would read]

 Downstream of this answer ([M]):
   features/y.md:88  — [confirm | correct | remove] — [one line why]

 [If the answer removes content:]
 ⚠ This answer REMOVES [N] entry points and reduces [file] to a stub. That is a
   deletion, not an edit. Confirm you want that before I write it.

 Apply all / apply some / cancel?"
```

A removal is called out separately and always. Deleting documented behaviour on
the strength of one person's recollection is the single worst outcome this step
can produce, and it must never happen quietly.

On approval:

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --apply --commit <source_commit>
```

for the textual edits, and apply the semantic edits directly, one file at a time.

### Step 4b: Read each changed document end to end

Steps 1–4 guarantee that every *line* is right. They do not guarantee the *document* is.

A dozen correct edits can still leave a document that no longer reads as one piece: a section whose
opening sentence promises something the corrected body no longer says, a count in a summary table
that three individually-correct removals have invalidated, two paragraphs that now say the same
thing because one was rewritten toward the other, a transition — "for the same reason" — whose
reason was deleted two edits ago.

None of that is visible from a diff. A diff shows lines; coherence is a property of the whole.

**So, for each document this step wrote to, re-read it from the top.** Not the diff — the document.
Look for five things:

1. **Summary figures that moved.** Totals, counts, "N of M" statements, severity tallies. If an
   answer removed content, something upstream almost certainly counted it.
2. **Openers that over-promise.** A section introduced as "three mechanisms" that now describes two.
3. **Orphaned connectives.** "Therefore", "for the same reason", "as above", "unlike the previous
   case" — each points at something that may no longer be there.
4. **Duplicated claims.** Two sites corrected toward the same answer now often say it twice.
5. **Tone drift.** A corrected line that reads as a restatement of the answer rather than as
   behaviour. Step 3's rule applies here too, on second reading.

Fix what you find, then note it in the Step 5 record. If a document needed structural work rather
than sentence repair — a section merged, split, or resequenced — say so explicitly. A reader a year
later should be able to tell an answer-driven rewrite from an original.

**Scope this honestly.** A single confirmation that changed one marker does not need a document
re-read. Trigger this step when any of the following is true:

- an answer **corrected** or **removed** content, rather than only confirming it
- three or more sites in one document were touched
- any summary, total or count changed
- the document is client-facing

A batch of pure confirmations can skip it. Say that you skipped it and why.

---

### Step 5: Record what happened

Append to `state-manifest.md` § User decisions log: the question, the answer, who
gave it, its strength, and which files changed. The lake should be able to explain
why a line reads as it does a year later.

Do **not** change any concept file's `snapct.source_commit`. That field means "the
commit this was derived from" and commit-drift detection depends on it. The
confirmation carries its own date and commit stamp inside the marker.

---

## What a confirmation looks like

On a feature page (contract v2) a rule line carries its confirmation in a field. An answered
question changes that one field, and nothing else on the line:

```
- BR-112 Refunds are allowed within 45 days of delivery
  source: services/refunds/validate.ts:41
  verified: a1b2c3d by Initial build
  confirmed: Priya Nair (client), 2026-09-12
```

`confirmed` is set **only here**, from an answer a person gave and `resolve.py --record` stored.
It reads `<person>, <date>`. Never touch `verified`: a person's answer does not stand in for a
check of the code, and only a tool that read the code sets it. If the answer changes what the
rule says, rewrite the sentence, leave `verified` as it is, and keep `confirmed` as
`needs-confirmation` until the person has seen the new wording.

A line may also carry `was:`, the sentence the plan held before `snap-build` changed it. When
a person's answer is applied to such a line, that is the sign-off: `resolve.py --apply` sets
`confirmed` and removes the `was:` line in the same edit. The question shows both sentences,
the old one marked `was:`, so the person sees what changed. If the answer changes the wording
again, rewrite the sentence and follow the rule above: `confirmed` stays `needs-confirmation`,
and so does `was:`, until the person has seen the new wording.

A line may carry `plan:`, what the planning documents want a built line to say after a person picked
the plan over the code (intake, merge mode; `step-01g-intake.md`). Intake applies those first decisions
itself, through `resolve.py --decisions`. A later answer to such a line's question ("The code does X.
The plan says Y. Build the plan, or keep the code?") is applied here. "Keep the code" removes `plan:`,
stamps the person, and adds a `kept-as-built` row to `prd/intake-changes.md` so the PM can update the
FSD. Any other answer leaves `plan:` for `snap-build` and stamps the person. The sentence, `source` and
`verified` are never touched either way.

How the person knew — measured, from memory, asked someone — is not part of the contract line.
`resolve.py` archives the full answer in `.snapct/answered/`, and Step 5 records it in the user
decisions log.

Prose in the older layout still carries an inline tag:

```
[CONFIRMED — Sam Okafor, 2026-09-04, @a1b2c3d, verified]
[CONFIRMED — Sam Okafor, 2026-09-04, @a1b2c3d, on authority]
[ESCALATED — finance lead, 2026-09-04]
```

A lake with no code yet (greenfield) has no commit to cite. Its stamp cites the plan revision
instead, from `plan_revision` in `lake.yaml`, and `resolve.py` fills it in when no commit is given:

```
[CONFIRMED — Sam Okafor, 2026-11-13, @plan-3, on authority]
```

`--check-stale` skips `@plan-` stamps. Intake resets `confirmed` when the planning text changes.

`verified` means the person measured something. `on authority` means they knew it.
Both are legitimate; they are not equivalent, and a reader deciding whether to
trust a line needs to be able to tell them apart.

---

## Outputs

- Updated concept files, each carrying a confirmation with its provenance (a `confirmed:` field on a feature page; an inline tag in the older layout)
- `state-manifest.md` § User decisions log, appended
- `prd/open-questions.md`, unchanged — it remains the record of what was asked
