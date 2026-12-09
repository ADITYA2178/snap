# Writing rules for generated documents

**This file is yours to edit.** It ships with four rules; add, change or remove them and the
next run follows what it says. Every document SnapCT writes — PRD, architecture, data model,
API, modules, assessment — is written to these rules.

Point `preferences.writing_rules` in `snapct/config.yaml` at a different file to use your
own instead. Set it to `none` to disable the whole thing.

**Who this is for.** A context lake is read by people who did not build the system, often in
a language that is not their first, frequently under time pressure, and often by an agent
that has to act on it. All three are served by the same thing: plain sentences that say one
fact each.

---

## Rule 1 — Write for a non-native English reader

Assume the reader is a competent engineer whose English is their second or third language.
They will not be defeated by a technical term. They will be slowed down by an idiom, a rare
word chosen for variety, or a sentence that has to be re-read to find its subject.

Prefer the ordinary word:

| Instead of | Write |
|---|---|
| leverage, utilise | use |
| myriad, plethora | many |
| aforementioned | this, that, the one above |
| in the event that | if |
| subsequent to | after |
| endeavour to ensure | make sure |
| it is worth noting that | *(delete it and state the thing)* |

Technical vocabulary is not complex English. `idempotent`, `denormalised` and `eventual
consistency` all stay — they are the precise words and there is no simpler equivalent. The
rule is about the words *around* the technical ones.

Never use an idiom. "Low-hanging fruit", "moving the needle" and "boiling the ocean" do not
survive translation, and half the time they are hiding a claim nobody has measured.

## Rule 2 — One idea per sentence

A sentence that carries three facts makes the reader hold two of them while parsing the
third. Split it.

> **Not this:** The `Job` collection is written by seven services, which makes it the most
> contended table in the system and therefore the one that has to be resolved first before
> any extraction can begin, since a shared writer means two deployments cannot be separated.

> **This:** Seven services write the `Job` collection. That makes it the most contended table
> in the system. Extraction cannot begin until it is resolved: a shared writer means two
> deployments cannot be separated.

Practical limits, not laws — break them when breaking them is clearer:

- Aim for 25 words or fewer per sentence.
- One subordinate clause is fine. Two is usually two sentences.
- If a sentence has more than one "and", "which" or "therefore", look at it again.

Lists are sentences too. A table or a bulleted list is often the honest shape for something
being forced into prose.

## Rule 3 — Technical depth over ornament

These are working documents. Their value is the `file:line`, the count, the condition under
which the behaviour changes — not the prose around it.

Cut anything that adds no fact:

- **Openers that say nothing.** "It is important to note that", "As we can see", "This
  section will describe".
- **Intensifiers.** "Very", "extremely", "significantly", "critically" — unless the word is
  carrying a measured claim, in which case give the measurement instead.
- **Sales language.** "Robust", "seamless", "powerful", "cutting-edge". A migration team
  reading that a legacy module is "robust" learns nothing.
- **Elegant variation.** Call the same thing the same name every time. If it is
  `updateSettlementAmount` in one paragraph, it is not "the settlement mutation" in the
  next — a reader who greps for one will not find the other.

> **Not this:** The authentication layer is a critically important and remarkably robust
> component that elegantly handles a myriad of edge cases.

> **This:** `packages/layer/src/sms.ts` handles OTP verification for both generations. It has
> one bypass branch (line 127) that runs before the stage gate, so it is active in production.

Depth is not length. The second version is shorter and says more.

---

## Rule 4 — Keep it short

Agents read the lake on every task, so every extra word costs tokens on every run, and a
reader under time pressure skims past padding. Say each fact once, in as few words as stay
clear.

- One fact per line. A list of facts is a list, not a paragraph.
- Do not restate what the page title, a heading or a nearby line already says.
- No summary of the page at its top or bottom, and no "this section describes" lines.
- Cite a source (`file:line`, a rule ID) instead of copying its content.
- Keep IDs, paths, code names and numbers exact; shorten the words around them.

> **Not this:** This section describes the rules that apply to the seat limit. As mentioned
> above, every tenant has a seat limit, and the rules below explain how it is enforced on
> each of the paths that add a member.

> **This:** A member add is refused at `maxUsers` (`platform/tenancy/seat-limit.ts:14`).

Short is not vague. Rule 3 still holds: drop the padding, never the specific fact.

---

## What these rules do not override

- **Citations stay.** Every claim keeps its `file:line`. Simplifying prose never means
  dropping the evidence.
- **Confidence markers stay.** `[VERIFIED]`, `[NEEDS CONFIRMATION]`, `[ASSUMED]` are part of
  the meaning, not decoration.
- **Precision beats simplicity when they conflict.** If the simple sentence is wrong, write
  the accurate one. Say "the skip fires only when the caller passes `options.serviceType`",
  not "junk records are skipped" — the second reads better and is false.
- **Templates and required sections are unchanged.** These rules govern how you write, not
  what sections exist.

---

## Adding your own

Keep the shape: a named rule, why it exists, and a before/after a writer can copy. A rule
stated only as a principle ("be clear") gets nodded at and ignored; one with an example gets
followed.
