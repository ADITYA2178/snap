# Step 07 — Resolve open questions

## Goal

Turn the lake's open markers into settled facts with an owner, or into escalations
with a name against them. This is the only step that writes *human* knowledge into
the lake; every other step writes what the code says.

Runs on demand, any number of times, against a lake that already exists. It is not
part of the build sequence and never blocks a phase.

---

## What makes this step worth a model

`snapct/tools/resolve.py --list` finds every open marker mechanically. On a real
lake that is dozens of them — a real Phase 1 lake produced 48.

**They are not 48 questions.** They are a handful of real questions, each showing
up in many places. On that lake the 48 collapsed to six, and one of those six
settled roughly half the markers on its own.

Recognising that is the whole job of this step. A script can find markers; only a
reader who understands the lake can see that "which implementation is live",
"why do these branches price fuel differently" and "what is the intended claim
status set" are three questions rather than thirty. **Ask the six, not the
forty-eight** — asking a busy stakeholder forty-eight near-duplicate questions is
how a resolution process gets ignored.

---

## Critical constraints

1. **Never invent an answer.** If nobody knows, that is `[ESCALATED]` with a name
   against it, which is more useful than a blank.
2. **Never attribute an answer to the person at the keyboard** unless they are the
   one answering. The operator is usually relaying; record who actually knew.
3. **Never write to concept files in this step.** Answers are recorded into the
   question file. Applying them to the lake is step-07b (S15 P4) and shows a diff
   first. A wrong answer propagated silently across a dozen requirement files is
   far worse than an open question.
4. **A confirmation is not a verification.** Everything else in the lake cites
   `file:line`; a confirmation cites a person. Record who, when, against which
   commit, and whether they measured it or are going from memory.

---

## Process

### Step 1: Read the open questions

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --list --json
```

Each entry carries a stable id, `file:line`, the marker type, and the claim it
sits in. Ids hash the claim text, not the line number, so they survive edits
elsewhere in the file.

**Read the `skipped` list too.** Two things stop a marker becoming a question, both
deliberate and both easy to miss:

- **backticked** — `` `[NEEDS CONFIRMATION]` `` names the marker where
  `[NEEDS CONFIRMATION]` uses it. Stripping references is what keeps the confidence
  legend from minting phantom questions, but authors backtick by reflex.
- **merged** — three `[NEEDS CONFIRMATION]` bullets with no blank line between them
  share one paragraph, so they share one claim and one id. The other two are folded in.

Neither is an error and neither needs fixing on the spot. Say what was skipped and
where, so whoever wrote the marker can decide. On one real batch these two cost four
questions the client was never asked, and the only symptom was a lower count.

**Fallback:** if the script cannot run, grep the lake for `[NEEDS CONFIRMATION]`,
`[ASSUMED]` and `[NEEDS HUMAN INPUT]` yourself and continue — ignoring backticked
references, which are the marker legend rather than real markers.

### Step 2: Consolidate into real questions

Group the markers by the *question behind them*, not by file or by marker type.
Two markers belong together when one answer settles both.

For each consolidated question, establish:

- **What is actually being asked**, in a sentence a non-engineer can answer.
- **Reach** — how many markers and which files it settles. This is what orders
  the list: ask the question that settles 20 markers before the one that settles
  one.
- **Who can answer it.** A finance question does not go to an engineer.
- **Whether it is checkable.** Some questions have an answer sitting in a
  dashboard, a config or the code itself rather than in someone's memory. The
  script flags these:

  ```bash
  python3 snapct/tools/resolve.py --output-dir {output_root} --status
  ```

  Its "may be answerable by checking rather than asking" section names the kind of
  check for each. **Offer the check before asking the question.** A measured
  answer records as `verified`; a remembered one records as `on authority`, and a
  reader deciding whether to trust the line needs to be able to tell them apart.
  Where you can run the check yourself, run it and say what you found rather than
  spending someone's attention on it.

Present the consolidated list before asking anything:

```
Output to user:
"[N] open markers in the lake, which are really [M] questions.

  1. [question]  — settles [k] markers across [files]  — ask: [role]  — [checkable?]
  2. …

 Which would you like to do? (default: 2, send them out)
   1) Work through them here
   2) Send them out — I'll write a file anyone can fill in without a terminal
   3) Read back answers — someone has returned a filled file
   4) Show me what's still open and who owes an answer"
```

### Step 3a: Work through them here

For each question, in reach order:

1. State the question, what it settles, and where the claim came from.
2. If it is checkable, offer to check rather than ask.
3. Take the answer. Then ask **who** it came from — never assume it is the
   operator — and **how they know**: `measured`, `from memory`, or `asked someone`.

   **If the answer contradicts the claim, say so as you record it.** Recording is a
   stamp: it marks the question settled and leaves the sentence untouched. A "no, it
   actually works the other way" answer therefore needs the claim rewritten as well, in
   `apply answers` (step-07b Step 3). Note it now, while you have the person, rather
   than discovering it in a diff later.
4. Record it:

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} \
  --record "<id>" "<answer>" "<who>" "<YYYY-MM-DD>" "<measured|from memory|asked someone>"
```

Record each answer as it is given, not in a batch at the end. A session that dies
half way should lose nothing.

**If the answer is "I don't know":** ask who would, record that as the escalation
owner, and move on. Do not press.

### Step 3b: Send them out

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --emit-questions \
  --commit <source_commit>
```

In a greenfield lake there may be no commit. Pass `--commit @plan-<plan_revision>` instead, with the
revision from `prd/sources.md`. The stamp then reads `[CONFIRMED — <person>, <date>, @plan-N, <strength>]`.
A line that carries `was:` is shown with the planned sentence next to the built one, so the person
can see what changed. Applying the answer removes `was:` (step-07b). A line that carries `plan:` is
shown with both sentences and the question "Build the plan, or keep the code?"; "keep the code"
removes `plan:` (step-07b).

Writes `{output_root}/prd/open-questions.md`: readable, fillable in any editor,
and parseable on return.

**One file, refreshed — not one per phase.** `resolve.py` scans the whole lake every time,
so a later phase's questions join the same document rather than starting a new one. That is
deliberate: whether the orders service calls pricing is an architecture claim and a
business-rule one at once, and whoever answers should get one file to fill in, not two that
overlap.

The sequence across a multi-phase build is therefore **emit → answers come back → apply →
emit again**. Applying is what settles a question, and a settled question is not re-asked:
`find_open_questions` skips anything already `[CONFIRMED — …]` or `[VERIFIED]`. So the second
emit carries what is still open plus whatever the new phase opened, and nothing already
answered.

**Apply before you re-emit.** Emitting rewrites the file whole, and answers recorded in chat
live in that file until they are applied. `resolve.py` refuses to overwrite a file holding
**unapplied** answers and names the way out; do that rather than reaching for `--force`.
Answers already applied do not block anything — they are settled, and the question is not
asked again.

**Every question file is kept before it is replaced**, in `.snapct/answered/`. This matters
more than it looks: an applied question drops out of the next emit because it is settled, and
its answer block goes with it. The lake keeps `[CONFIRMED — who, date, commit, strength]`,
which records *who answered and how they knew* and never *what they said*. Without the
archive, the substance of every answer a client gave is gone by the end of a multi-phase run.

**Log each answer as a `decision` event too.** After recording one — in chat or from a
returned file — append it to the run log (see `SNAPCT.md` § State management):

```jsonc
{"kind":"decision","question":"may a user view another user's orders?",
 "answer":"no — only their own, plus supervisors for their branch","who":"operator"}
```

The archive keeps the whole document; the log makes answers countable across runs, which is
what tells anyone later whether the resolution loop is worth its cost. Keep the answer to one
line — the log refuses newlines and anything over 500 characters, and the full text is in the
archive.
**Know what this file is, and what it is not.** It renders one block per raw marker, in
file order. **None of Step 2's work is in it** — not the grouping, not the ordering by
reach, not who to ask, not what was checkable. That consolidation lives in the
conversation you just had, and the emitter cannot see it (see `tooling-backlog.md` 18).

So it is the right file for **an engineer who knows this codebase** and will work down a
list. It is the wrong file to put in front of a client architect: sixty-seven blocks in
file order, with the question that settles twenty markers sitting below one that settles
one, reads as a tool's output rather than as a request for someone's time.

**When the questions are going to someone outside the team, write the document yourself**,
from your Step 2 consolidation:

- lead with anything that is a **finding rather than a question** — something that needs a
  decision, not an answer. Say plainly it is not a question;
- one block per consolidated question, ordered by what it settles, each carrying the
  `file:line` evidence behind it;
- name the audience, and say which blocks matter most if they answer nothing else;
- mark anything you already measured as measured, so nobody spends attention on it.

Keep the emitted `open-questions.md` as the machine record. Answers that come back against
a document you wrote by hand are recorded one at a time:

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} \
  --record "<id>" "<answer>" "<who>" "<YYYY-MM-DD>" "<how they know>"
```

That is more work than a round trip and it is the current cost of a document worth
sending. Say so in `state-manifest.md` § Tooling gaps when you do it — it is exactly the
kind of hand-work that should become tooling.

If the command prints a `skipped:` line, run it again with `--explain-skips` and
surface it before sending the file out. A question that never made it into the file
comes back as an answer nobody gave, weeks later, from a client who was never asked.

Tell the user what to do with it:

```
Output to user:
"Written to {output_root}/prd/open-questions.md — [N] questions.

 Send it to whoever can answer. They fill in the four fields under each question
 and send it back; they need no tooling and no terminal. Partial is fine — an
 unanswered block is simply left open.

 When it comes back, run 'resolve' again and choose 'read back answers'."
```

Where different questions belong to different people, say which questions matter
to whom rather than sending everyone all of them.

### Step 3c: Read back answers

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --read-answers --json
```

Report what came back, and **report the problems as prominently as the answers**:
an answer with no attribution, or a block whose metadata was edited away, is not
silently dropped. Those need a reply to the sender, not a shrug.

An answer recorded as `measured` becomes `verified`; `from memory` and
`asked someone` become `on authority`. Both are legitimate; they are not the same.

### Step 3d: Show what is still open, and what may have gone stale

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --status
python3 snapct/tools/resolve.py --output-dir {output_root} --check-stale --commit <HEAD>
```

List unanswered questions with their reach and their escalation owner where one
was recorded. This is the view for someone asking "what is blocking this lake from
being trusted".

**Staleness is part of that answer.** A confirmation is true as of a moment. Six
months and four hundred commits later it may not be, and nothing else in the lake
would say so — the person who knew has moved on and the line still reads as
settled fact. `--check-stale` reports confirmations made against a commit the lake
has since passed.

A stale confirmation is **not** automatically wrong, and must not be silently
reverted to an open question. Report it, say what changed underneath it, and let a
human decide whether it still holds. Re-asking a question that is still settled is
its own kind of waste.

---

## After answers are in

Answers live in the question file. They are **not yet in the lake**.

Applying them — rewriting the claim, changing `[NEEDS CONFIRMATION]` to
`[CONFIRMED — Name, date, @commit, strength]`, and following the answer's reach
through every file it touches — is the next phase (S15 P4) and shows a diff before
writing anything.

Until then, say so plainly rather than implying the lake is updated:

```
Output to user:
"[N] answers recorded in open-questions.md, [M] still open.
 The lake itself is unchanged — applying answers is a separate step that will show
 you a diff before it writes."
```

### Hand off to step-07b without being asked

Whenever this step records **one or more** answers — in chat, from a returned file, or through
`--record` — load `snapct/steps/step-07b-apply-answers.md` and continue into it. Do not wait for the
user to type `apply answers`.

Answers that sit recorded-but-unapplied are the one state that makes an unrelated lake edit
dangerous (step-08 Constraint 1), so the gap between recording and applying should be as short as
the diff approval allows.

Handing off is not the same as writing. Step-07b's own gate still stands: it shows the whole diff
and writes nothing without approval. So the handoff costs the user a review, never a surprise.

```
Output to user:
"[N] answers recorded. Moving straight into applying them — I'll show you the full
 diff before anything is written."
```

Two cases do not hand off, and say why instead:

- **`--read-answers` reported problems.** An answer with no attribution cannot be placed. Resolve
  that with whoever sent the file first.
- **A write-back batch (step-08) is mid-flight.** Finish it, re-run the id diff, then apply.

---

## Outputs

- `{output_root}/prd/open-questions.md` — the question file, with whatever answers
  have been recorded so far
- Nothing else. This step does not modify concept files.
