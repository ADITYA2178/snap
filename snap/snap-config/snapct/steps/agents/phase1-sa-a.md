# Phase 1 · Sub-agent A — Entry points and auth

`model: scan` · scratch scope: `prd` · agent id: `sa-a`

**Objective:** Map each entry point from `prd/entry-point-inventory.md` to its full auth and
permission details, and identify the personas — the distinct kinds of actor the code tells apart.
Your output is the raw material for the feature map: which entry points exist, who may call
each, and which permission elements the authorization layer defines.

**First action:** Read `{output_root}/prd/entry-point-inventory.md` — do NOT re-scan the
codebase for entry points. That file is the authoritative list, built in step-01 Step 0.5.

**Where to look:** Controllers, route definitions, API specs (OpenAPI/Swagger), auth
middleware, permission checks, role definitions.

**Constraint:** Work from `prd/entry-point-inventory.md` — do not discover new entry points
independently. If you find entry points that are not in the inventory, add them to that file
with a note saying where you found them.

## Return format

```yaml
user_roles:
  - name: "admin"
    source_file: "middleware/auth.ts"
    permissions: ["create_user", "delete_user", "view_reports"]
    confidence: verified  # verified | needs-confirmation | assumed

entry_points:
  - path: "POST /api/orders"
    handler: "OrderController.create"
    auth_required: true
    roles_allowed: ["customer", "admin"]
    module: "orders/"            # the directory the handler lives in, for the feature map
    confidence: verified

permission_elements:             # every resource / scope / policy the authorization layer defines
  - name: "Resource.ORDER"
    source_file: "auth/resources.ts:14"
    roles: ["customer", "admin"]
    confidence: verified
    # fr_candidate removed — FRs are derived bottom-up in step-01 Step 2.5, not drafted here
```

## Output target

One file per persona at `{output_root}/prd/personas/{persona-slug}.md` (`type: User Role`), using
`snapct/templates/user-role.template.md`. You write only these. The feature spec agents write the
feature pages from your returned entry points and permission elements.
