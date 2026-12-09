# Phase 2 · SA-2 — APIs and flows

`model: scan` · scratch scope: `architecture` · agent id: `sa-2`

> Runs under **both** use cases. For `rewrite`, the API contracts you extract are the interface
> the new system must replicate, so completeness matters more than narrative.

**Objective:** Extract all API endpoints, map request flows, and identify module interactions.

**Where to look:** Start with the `stack_hints.entry_points`, `stack_hints.auth` and
`stack_hints.authz` values in your dispatch, and with the `entry_point_candidates` in your
repo-map slice. Fallback: controllers/route definitions, OpenAPI specs, middleware pipeline,
service-to-service calls, event handlers.

**Fills:** `architecture/index.md` — high-level process flow, module-wise process flows,
system/user-centric module data flow. `api/index.md` + `api/endpoints/{slug}.md` — one file
per endpoint, with its sequence diagram.

## Return format

```yaml
api_endpoints:
  - method: "POST"
    path: "/api/v1/orders"
    handler: "OrderController.create"
    module: "orders"
    auth_required: true
    description: "Create a new order from cart"
    calls_downstream: ["PaymentService.authorize", "InventoryService.reserve"]

module_interactions:
  - from: "orders"
    to: "payments"
    mechanism: "direct service call"
    operations: ["authorize", "capture", "refund"]
  - from: "orders"
    to: "inventory"
    mechanism: "event (order.placed)"
    operations: ["reserve stock"]

high_level_flow:
  description: "Request → Auth middleware → Controller → Service → Repository → Database"

# Cross-module coupling map — used to generate blast-radius-map.json.
# Record ONLY cross-boundary coupling — skip anything between files in the same module.
# Skip node_modules and .d.ts declaration files.
cross_module_imports:
  - importing_module: orders
    imported_file: "src/common/pagination.helper.ts"
    imported_by: "src/modules/orders/controllers/order.controller.ts"
    evidence: import
  - importing_module: ordering
    imported_file: "src/Services/Catalog/CatalogModule.cs"
    imported_by: "src/Services/Ordering/OrderingModule.cs"
    evidence: declared        # [DependsOn(typeof(CatalogModule))]
```

## Where the coupling is, when it is not an import statement

**Start with import/require/from statements** — on TypeScript, JavaScript, Python, Go and
Ruby they carry the coupling and this is a file-to-file scan.

**On everything else they do not, and scanning them returns nothing while looking like it
worked.** A C# `using` names a namespace, not a file. A Spring `@Autowired` names a type the
container will supply. Django's coupling is in `settings.py`, Laravel's in the service
container. If you scan imports on those stacks and return an empty
`cross_module_imports`, the blast-radius map has no edges, and every consumer of it —
Phase 3's batch order among them — silently falls back to guessing by size.

So look for what the stack actually declares:

| Stack | Where a cross-module dependency is stated |
|---|---|
| .NET / ABP | `[DependsOn(typeof(OtherModule))]` on an `AbpModule` class; `<ProjectReference>` in `*.csproj`; `services.AddX()` registrations naming another module's types |
| Spring | `@Import`, `@ComponentScan` basePackages, `@Autowired`/constructor injection of a type owned elsewhere |
| Django | `INSTALLED_APPS`, cross-app `ForeignKey`, signal receivers registered across apps |
| Laravel / Symfony | Service-provider registrations, container bindings, PSR-4 namespaces crossing a module root |
| Rails | `require_dependency`, engine mounts, cross-namespace model associations |

Record these in the same shape. `imported_file` is the file that *states* the dependency's
target — the module class, the `.csproj`, the settings entry — and `imported_by` is the file
that declares it. Set `evidence: declared` rather than `import`, which is a value the
blast-radius schema already carries, so a later reader can tell a parsed edge from a read one.

**If you genuinely find no cross-module coupling, say so explicitly in your return** rather
than returning an empty list. "Twenty services with no coupling between them" is a finding
about the architecture and someone will want to know it. An empty list is indistinguishable
from a scan that looked in the wrong place, and that ambiguity is what this section exists to
remove.

## Scratch offload — cross_module_imports

`cross_module_imports` can be extremely large on codebases with many files. Write it to disk:

```
Write the full cross_module_imports list to:
  {output_root}/.scratch/architecture/_/sa-2-cross-module-imports.yaml

Return in-context only: api_endpoints, module_interactions, high_level_flow.
```

The orchestrator reads that file when generating `blast-radius-map.json`
(step-02 Step 1.2, item 16).
