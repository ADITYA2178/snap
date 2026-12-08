# Stories schema

`stories.yaml` — the optional output of Story Breakdown: a top-level YAML list, one entry per story, in execution order — stories run top to bottom. Sibling of `SPEC.md`, discovered by its fixed filename (same convention as `SPEC.md` and `.memlog.md`); never listed in `companions:`, never referenced from frontmatter.

## Fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| `id` | string | yes | Identity, unique within the file. Compared for equality and used as a filename prefix; carries no other meaning. Use unpadded integers (`"1"`), or composites (`"3-2"`) when the epic sits inside a larger project spec. No zero-padding — execution order is the list order, not filename sort. Pinned once the story's spec file exists (see Update semantics); until then it may be renumbered. |
| `title` | string, one line | yes | Display name; becomes the story's heading downstream. |
| `description` | string | yes | What this story covers, pointing into `SPEC.md` — not a story spec. Keep it to two sentences; a writing rule, not something tooling enforces. |
| `spec_checkpoint` | boolean | no (default `false`) | Set by the human at breakdown time; read only by the dispatching caller, never by the implementing dev skill. When true, a human reviews the story spec between planning and implementation. |
| `done_checkpoint` | boolean | no (default `false`) | Caller-only, like `spec_checkpoint`. When true, dispatch pauses after this story completes, before anything further runs. |
| `invoke_dev_with` | string | no (default `""`) | Free text appended verbatim to the prompt that dispatches this story; the implementing dev skill reads it as part of its prompt, and nothing else interprets it. If the text needs structure, put it inside the string. Which dev skill to invoke is the caller's configuration, never data in this file. |

## Validity rules

1. Every entry parses with all required fields; ids unique.
2. Ids are prefix-free under the `<id>-` filename-matching convention: no id may equal another id plus a dash-suffix (`"3"` and `"3-2"` cannot coexist).
3. No `status` field, ever.
4. Ids are YAML strings, always quoted, containing only letters, digits, and dashes. An unquoted `id: 1` parses as a number and breaks string comparison; characters like `/` or `*` break the filename match.

## Example

```yaml
- id: "1"
  title: Add rate limiting to the public API
  description: >-
    Introduce a token-bucket limiter in front of the public endpoints;
    return 429 with a Retry-After header on limit breach.
  spec_checkpoint: true
  invoke_dev_with: >-
    Rate limit state must be shared across instances; use the existing
    Redis client, not in-process memory.
- id: "2"
  title: Expose limiter metrics to the ops dashboard
  description: >-
    Emit per-route accept/reject counters the existing dashboard can
    scrape; no new dashboard panels in this story.
```

## Update semantics

Updates to `stories.yaml` go through Story Breakdown: append the change to `.memlog.md`, then re-derive. An id is pinned once its story spec file exists (any `stories/<id>-*.md` in the spec folder): a pinned story keeps its id through edits, its removal retires the id, and retired ids are never reassigned. Stories with no spec file yet may be renumbered, reordered, or removed freely on re-derive — typically so ids keep following list order. Never give a story an id that collides with a `stories/` file belonging to a different story.

## Companion file: `stories-functional.md`

Story Breakdown also produces `stories-functional.md`, a sibling of `stories.yaml` inside the spec folder, rendered from `{workflow.functional_stories_template}`. Same fixed-name convention as `stories.yaml` and `SPEC.md`: discovered by name, never listed in `companions:`, never referenced from frontmatter.

**1-1 mapping, mandatory.** Every `stories.yaml` entry has exactly one matching entry in `stories-functional.md`, same `id`, same list order. The two files are always regenerated together — never one without the other. `stories.yaml` carries the dispatch fields (`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`); `stories-functional.md` carries the functional shape.

**Functional-shape fields** (rendered from `assets/functional-stories-template.md`):

| Section | Use |
|---|---|
| User story (`As a / I want to / so that`) | required |
| Context | recommended — include when it adds meaningful background |
| Acceptance criteria (GIVEN/WHEN/THEN, ≥1 scenario; about 3–5 as a guide) | required — not optional |
| Validations (input checks, mandatory fields, business rules, data constraints) | contextual |
| Edge cases (table) | recommended — omit if none apply |
| Out of scope | required |
| Assumptions | contextual |
| References & dependencies | required — write "None" when there are none |
| Open questions | contextual |

Source this content from `SPEC.md` and its companions, not invented. When the spec doesn't cover something the template needs, ask the user rather than fabricating it. Content is a `[proposed]` item from the story analyst until the user confirms it.

**Acceptance criteria are not optional.** A story entry with no AC scenario fails validation the same way a `stories.yaml` entry missing `intent`/`description` would — fix it before presenting, never ship a story with an empty AC section. Required sections (User story, Acceptance criteria, Out of scope, References & dependencies) must be present in every entry. Recommended and contextual sections are included only when they carry real content; don't pad with boilerplate, and don't repeat the same information across sections.

**Jira line (optional, written by another skill).** After `snap-jira-story-sync` creates a story in Jira it writes `**Jira:** [KEY](url)` on its own line directly under that story's `## Story {{id}}: {{title}}` heading in `stories-functional.md`. It is not a functional-shape field: never author one, never validate for one, and carry an existing one over by id when re-deriving the file. The sync skill ignores the line when it reads the story text.

Re-derive semantics match `stories.yaml`: both come from `.memlog.md`, both regenerate on the same update pass, ids stay in lockstep because they're re-derived from the same log entries.
