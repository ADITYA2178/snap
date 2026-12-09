---
type: Deployment Guide
title: "[System Name] — Deployment Guide"
description: "Local dev setup, infrastructure, and CI/CD pipeline for [System Name]"
resource: "[repo-relative or GitHub blob path to infra/CI config]"
tags: [deployment, infrastructure]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# Deployment Guide: [System Name]

## 1. Local development setup

<!-- Agent: Fill from SA-1. Step-by-step instructions a new 
  developer would follow to run the system locally. -->

[TODO]

<!-- Example:

### Prerequisites
- Node.js 20+
- PostgreSQL 15
- Redis 7
- Docker (optional, for containerized setup)

### Setup steps

1. Clone the repository: `git clone [repo-url]`
2. Install dependencies: `npm install`
3. Copy environment file: `cp .env.example .env`
4. Configure `.env` with local database credentials
5. Run migrations: `npm run migration:run`
6. Seed test data: `npm run seed`
7. Start the server: `npm run start:dev`
8. API available at: `http://localhost:3000`

### Docker alternative

```bash
docker-compose up -d
```

### Common issues

| Issue | Solution |
|-------|---------|
| Port 3000 already in use | `PORT=3001 npm run start:dev` |
| Migration fails | Check DATABASE_URL in .env matches local PostgreSQL |
| Redis connection refused | Ensure Redis is running: `redis-cli ping` |

-->

---

## 2. Infrastructure overview

<!-- Agent: Fill from SA-4. High-level description of where 
  the system runs and what managed services it depends on. -->

[TODO]

<!-- Example:

| Component | Service | Details |
|-----------|---------|---------|
| Compute | AWS ECS (Fargate) | 3 services, auto-scaling |
| Database | AWS RDS | PostgreSQL 15, db.r6g.large, Multi-AZ |
| Cache | AWS ElastiCache | Redis 7, cache.r6g.large |
| Object storage | AWS S3 | Report exports, file uploads |
| Message queue | AWS SQS | Order events, notification dispatch |
| CDN | AWS CloudFront | Static assets + API caching |
| DNS | AWS Route53 | Domain management |
| CI/CD | GitHub Actions | Build → ECR → ECS deploy |
| Monitoring | Datadog | APM, logs, dashboards |
| Secrets | AWS Secrets Manager | API keys, DB credentials |

-->

---

## 3. Deployment diagram

<!-- Agent: Fill from SA-4. C4 Deployment diagram.
  Show where each service from ../architecture/index.md actually runs.
  Map services to infrastructure nodes (regions, VPCs, clusters, etc.)
  
  Create separate diagrams for production vs development if they 
  differ significantly.
-->

[TODO]

<!-- Example (production):

```mermaid
flowchart TB
    subgraph AWS["AWS us-east-1"]
        subgraph VPC["VPC 10.0.0.0/16"]
            subgraph Public["Public Subnet"]
                ALB[Application Load Balancer]
            end
            subgraph Private["Private Subnet"]
                subgraph ECS["ECS Cluster"]
                    BFF[BFF Service<br/><small>2 tasks</small>]
                    OrderSvc[Order Service<br/><small>3 tasks</small>]
                    PaymentSvc[Payment Service<br/><small>2 tasks</small>]
                    UserSvc[User Service<br/><small>2 tasks</small>]
                end
                RDS[(RDS PostgreSQL<br/><small>Multi-AZ</small>)]
                Redis[(ElastiCache Redis)]
            end
            subgraph Lambda["Lambda Functions"]
                NotifLambda[Notification Handler]
                ReportLambda[Report Generator]
            end
        end
        SQS[SQS Queues]
        S3[S3 Bucket]
        CloudFront[CloudFront CDN]
    end
    
    Internet([Internet]) -->|HTTPS| CloudFront
    CloudFront -->|HTTPS| ALB
    ALB --> BFF
    BFF --> OrderSvc & UserSvc & PaymentSvc
    OrderSvc & UserSvc --> RDS
    OrderSvc --> Redis
    OrderSvc -.-> SQS
    SQS -.-> NotifLambda & ReportLambda
    ReportLambda --> S3
```

-->

---

## 4. Environment variables

<!-- Agent: Fill from SA-4. All environment variables the system reads,
  their purpose, and whether they contain sensitive values. -->

[TODO]

<!-- Example:

| Variable | Purpose | Sensitive | Default |
|----------|---------|-----------|---------|
| DATABASE_URL | PostgreSQL connection string | Yes | — |
| REDIS_URL | Redis connection string | Yes | — |
| JWT_SECRET | Token signing key | Yes | — |
| JWT_EXPIRY | Access token lifetime | No | `15m` |
| STRIPE_API_KEY | Payment gateway credentials | Yes | — |
| STRIPE_WEBHOOK_SECRET | Webhook signature verification | Yes | — |
| SENDGRID_API_KEY | Email service credentials | Yes | — |
| NODE_ENV | Environment flag | No | `development` |
| PORT | HTTP server port | No | `3000` |
| LOG_LEVEL | Logging verbosity | No | `info` |
| CORS_ORIGINS | Allowed frontend origins | No | `http://localhost:3001` |

-->

---

## 5. CI/CD pipeline

<!-- Agent: Fill from SA-1 + SA-4. Describe the build and deploy pipeline. 
  Include a Mermaid diagram if the pipeline has multiple stages. -->

[TODO]

<!-- Example:

```mermaid
flowchart LR
    Push[Git Push] --> Lint[Lint + Type Check]
    Lint --> Test[Unit + Integration Tests]
    Test --> Build[Docker Build]
    Build --> Push2[Push to ECR]
    Push2 --> Deploy[Deploy to ECS]
    Deploy --> Smoke[Smoke Tests]
    Smoke --> Done[✓ Live]
```

| Stage | Tool | Duration | Blocks deploy? |
|-------|------|----------|---------------|
| Lint | ESLint + tsc | ~30s | Yes |
| Unit tests | Jest | ~2min | Yes |
| Integration tests | Jest + testcontainers | ~5min | Yes |
| Docker build | Docker | ~3min | Yes |
| Push to registry | AWS ECR | ~1min | Yes |
| Deploy | ECS rolling update | ~5min | — |
| Smoke tests | Custom HTTP checks | ~1min | Rollback on failure |

-->
