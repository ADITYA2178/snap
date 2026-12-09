# Phase 2 · SA-1 — Structure and stack

`model: scan` · scratch scope: `architecture` · agent id: `sa-1`

**Objective:** Map the project skeleton, tech stack, and third-party dependencies.

**Where to look:** Start from the repo-map slice in your dispatch — `dirs`, `languages`,
`totals`, `manifests` and `module_pattern_candidates` already give you the folder tree with
per-directory file/LOC counts and every manifest's real path. Your job is to explain what
those directories are *for* and to confirm the boundary candidates, not to re-derive the tree.
Read the manifests the map lists, plus config files, Dockerfile, docker-compose and CI config.
Your dispatch also carries the `stack_hints` keys relevant to you (primary manifest inferred
from `stack_hints.entry_points`, `stack_hints.schema`, `stack_hints.autoloading`).

Fallback, if your dispatch carries no repo-map slice: `package.json` / `pom.xml` /
`requirements.txt` / `go.mod`, folder tree (3 levels), config files, Dockerfile,
docker-compose, CI config.

**Fills:** `architecture/index.md` — tech stack, project structure, third-party dependencies,
local development setup.

## Return format

```yaml
tech_stack:
  language: "TypeScript 5.x"
  framework: "NestJS 10"
  runtime: "Node.js 20"
  build_tool: "npm"
  test_framework: "Jest"

project_structure:
  - path: "src/modules/"
    purpose: "Feature modules (orders, users, payments, etc.)"
    children: ["orders/", "users/", "payments/", "notifications/"]
  - path: "src/common/"
    purpose: "Shared utilities, decorators, guards"

# Module file ownership — used to generate blast-radius-map.json.
# Record every directory that constitutes a module or shared area.
# type values: feature-module | shared-utility | config | infrastructure | generated | vendor
module_file_ownership:
  - module: orders
    glob: "src/modules/orders/**"
    type: feature-module
  - module: payments
    glob: "src/modules/payments/**"
    type: feature-module
  - module: common
    glob: "src/common/**"
    type: shared-utility

third_party:
  - name: "Stripe SDK"
    purpose: "Payment processing"
    version: "14.x"

local_setup:
  prerequisites: ["Node.js 20", "PostgreSQL 15", "Redis 7"]
  env_file: ".env.example"
  commands:
    install: "npm install"
    migrate: "npm run migration:run"
    start: "npm run start:dev"
```

## Scratch offload — module_file_ownership

`module_file_ownership` can be large for projects with many modules. Write it to disk:

```
Write the full module_file_ownership list to:
  {output_root}/.scratch/architecture/_/sa-1-module-ownership.yaml

Return in-context only: tech_stack, project_structure (top-level summary), third_party,
local_setup.
```

The orchestrator reads that file when generating `blast-radius-map.json`
(step-02 Step 1.2, item 16).
