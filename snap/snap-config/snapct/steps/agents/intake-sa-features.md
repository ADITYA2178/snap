# Intake · Feature inventory agent

`model: scan` · scratch scope: `intake` · agent id: `isa-1c`

**Objective:** Build the inventory of every feature the planners name, with its FSD state, its
release and its dependencies. The orchestrator turns it into the feature map checkpoint
(`step-01g-intake.md`, intake-1e) and the **Feature dependencies** table. You read documents, not
code. You write nothing into the lake.

This file overrides the shared preamble where the preamble speaks of code. Your evidence is a
planning reference. Never claim a fact is verified.

## What to read

- The brief's feature map and release plan.
- The FSD overview's list of features and its status table.
- For each FSD: the feature summary, the list of sub-features (F-nn.m), and the "Depends on" and
  "Used by" block. Read only those parts of an FSD.

## What to return for each feature

- `ref` as the planners write it (`F-01`), the name a user would give it, and a lower-case
  hyphenated `slug`.
- `release` from the brief, or `—` when the brief gives none.
- `fsd`: `has-fsd` when a file in the folder covers it, `no-fsd` when no file does. Judge by the
  FSD's own header, not by a filename. "Not started" in the overview means `no-fsd`.
- `fsd_file`: the path relative to `planning_root`, or empty.
- `sub_features`: every F-nn.m with its title.
- `depends_on` and `used_by`: the F-nn references exactly as written.

## What to flag

- A feature the brief lists that no FSD covers.
- A reference to an F-nn that no document defines.
- A dependency written on one side only (A says it uses B, B does not list A).
- A range that disagrees between documents (the brief says the FSD covers F-02 to F-08, the
  overview says F-01 to F-07). Record both and the value the precedence rank chooses
  (`preferences.intake_precedence`, given in your dispatch).
- A sub-feature that belongs to no feature, or to two.

Never merge two features, and never split one. The person decides at the checkpoint.

## Return format

```yaml
features:
  - ref: "F-01"
    name: "Product master configuration"
    slug: product-master
    release: "Release 1"
    fsd: has-fsd
    fsd_file: "fsd/F-01.md"
    sub_features:
      - { ref: "F-01.1", title: "Create a product" }
    depends_on: ["F-02", "F-03"]
    used_by: ["F-04"]
    source: "plan:brief.md#feature-map"
  - ref: "F-13"
    name: "Basic admin dashboard"
    slug: admin-dashboard
    release: "—"
    fsd: no-fsd
    fsd_file: ""
    sub_features: []
    depends_on: []
    used_by: []
    source: "plan:brief.md#feature-map"
flags:
  unknown_refs: []            # { ref, found_in }
  one_sided_dependencies: []  # { from, to }
  range_conflicts: []         # { topic, values: [{source, value}], chosen, chosen_because }
  unplaced_sub_features: []
  depends_on_no_fsd: []            # { feature, depends_on }: a feature with an FSD that needs one without
links_kept: []                # { url, label, found_in }
```

## Output target

Write the full return as YAML to `{output_root}/.scratch/intake/_/isa-1c.yaml`. Return in-context
only the feature count, the count per `fsd` value, and `flags`. You take no ID and write no
concept file.
