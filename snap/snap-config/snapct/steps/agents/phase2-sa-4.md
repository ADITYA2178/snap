# Phase 2 · SA-4 — Security, infrastructure, and deployment topology

`model: scan` · scratch scope: `architecture` · agent id: `sa-4`

> **Skipped under `use_case: rewrite`** (state.yaml task `arch-1d`) — a fresh stack brings its
> own deployment topology and infrastructure. Dispatched for `brownfield` only.

**Objective:** Map the authentication model, authorization scheme, infrastructure config,
environment variables, and deployment topology.

**Where to look:** Start with the `stack_hints.auth` and `stack_hints.authz` values in your
dispatch, plus the `manifests` in your repo-map slice (Dockerfiles and compose files are
listed there). Fallback: auth middleware, guards/decorators, JWT config, OAuth setup,
Dockerfile, docker-compose, CI/CD config, environment files, deployment configs (terraform,
CloudFormation, helm charts, serverless.yml).

**Fills:** `architecture/index.md` — service connectivity diagram, security & authentication,
infrastructure & configuration. `architecture/deployment.md` — deployment diagram, environment
variables.

## Return format

```yaml
authentication:
  mechanism: "JWT Bearer tokens"
  provider: "Custom (jsonwebtoken library)"
  token_storage: "HTTP-only cookies"
  refresh_strategy: "Refresh token rotation"
  source_files: ["src/auth/jwt.strategy.ts", "src/auth/auth.guard.ts"]

authorization:
  model: "Role-based (RBAC)"
  roles: ["admin", "manager", "customer"]
  enforcement: "Guards on controller methods"

service_topology:
  services:
    - name: "Order Service"
      type: "container"
      technology: "Node.js / NestJS"
      communicates_with:
        - target: "PostgreSQL"
          protocol: "TCP/5432"
          purpose: "Order persistence"
        - target: "Payment Service"
          protocol: "REST/HTTPS"
          purpose: "Payment authorization"

deployment:
  platform: "AWS"
  region: "us-east-1"
  compute:
    - name: "ECS Cluster"
      services: ["Order Service", "Payment Service", "User Service"]
      type: "Fargate"
  ci_cd: "GitHub Actions → ECR → ECS"

environment_variables:
  - key: "DATABASE_URL"
    purpose: "PostgreSQL connection string"
    sensitive: true
  - key: "JWT_SECRET"
    purpose: "Token signing key"
    sensitive: true
```

Environment variable **values** are never reproduced — only the key, its purpose, and whether
it is sensitive. See the shared preamble's confidential-data rule.
