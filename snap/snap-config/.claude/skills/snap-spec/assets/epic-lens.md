# Epic-lens checklist

Run after the five-field kernel is distilled and before Self-Validate. It finds what a product owner needs from an epic that the kernel may have dropped. It never invents content: a gap is flagged and asked about, not filled.

## Method

For each item, mark it from the input, companions and memlog:

- `found`: the input states it. Make sure it landed in the place listed.
- `inferred`: the input implies it but does not say it. Write it as an **Assumption**.
- `missing`: neither. It becomes an **Open Question**, unless the item does not apply to this work (then `n/a`, no question).

## Items

| # | Item | Lands in | Ask when missing |
|---|---|---|---|
| 1 | Business need and today's problem, with evidence | Why | Who is affected and what evidence shows it? |
| 2 | Business impact (revenue, cost, risk, customer experience) | Why, closing sentence | What changes for the business if this ships? |
| 3 | Objectives as outcomes | Capability `success`, Success signal | What outcome should this achieve? |
| 4 | Success measure with baseline and target | Success signal | What is the measure, today's value, the target and the date? |
| 5 | In scope, at capability level | Capabilities | Is anything in the input outside what this builds? |
| 6 | Out of scope, each with a reason | Non-goals | What might a reader expect that this does not include, and why not? |
| 7 | Business rules a story must follow, including ones that do not bend design | Constraints (design-bending), `business-rules.md` companion (the rest) | Which rules must the solution follow? |
| 8 | Impact on existing features: modules, roles, integrations, data, reports, notifications | Impact on existing (detail in `current-state.md`) | Prefer the context scan. Ask only if the scan found nothing and the work changes a live product. |
| 9 | External dependencies: client teams, systems, data, decisions | Dependencies | What does this rely on? |
| 10 | Assumptions taken as true | Assumptions | n/a unless implied |
| 11 | Open questions | Open Questions | n/a: collected from the other items |
| 12 | Domain terms the team may not know | `glossary.md` companion | Which terms need defining? |

## Rules

- Do not add a section or companion for an item that is `missing` or `n/a`. Optional sections appear only with content.
- Flag, never coach: do not suggest an answer or a number.
- **Interactive:** after the first distill, put every `missing` item to the user in **one batched round**, ordered by how much a decision depends on it. Log each answer to the memlog (`--type direction`) and re-derive. Anything unanswered stays an Open Question.
- **Headless:** no probing. Every `missing` item becomes an Open Question, logged to the memlog.
- On an update, check only items the change touches. An item already answered in the memlog is never asked again.
- Record the result as one `--type event` memlog entry: counts of found, inferred, missing, n/a.
