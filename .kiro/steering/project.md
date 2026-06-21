# AI Lead Gen — Project Steering

## What This Project Is
AI-powered lead generation engine for the Indian market.
Pipeline: Discover → Enrich → Detect → Score → Push → Trigger → Learn (feedback loop).

## Repo
https://github.com/vpsathish05/ai-lead-gen

## Stack
- Python 3.11, FastAPI, SQLAlchemy (async), PostgreSQL, Redis, Celery
- AI: OpenAI + Anthropic for summaries and signal extraction
- CRM: Salesforce, HubSpot, Zoho
- Observability: structlog (JSON in prod), Sentry, Prometheus
- Infra: Docker Compose (local), GitHub Actions CI

## Project Layout
```
src/
  core/         config, models, db, logging
  discover/     fetch companies from MCA, Udyam, Google, IndiaMART, LinkedIn
  enrich/       website SEO, LinkedIn, news analysis
  detect/       buying signal detection (hiring, funding, expansion, SEO gap, ads)
  score/        weighted scoring → HOT(80+) / WARM(60-79) / COLD(<60)
  push/         CRM adapters (Salesforce, HubSpot, Zoho)
  trigger/      outreach automation + feedback loop
  pipeline.py   orchestrates all 6 stages
infra/docker/   Dockerfile, docker-compose.yml
.github/        CI workflow (lint → mypy → pytest → docker build)
```

## Coding Standards
- All new modules follow the pattern already established in src/
- Use async/await throughout; no blocking I/O in pipeline stages
- Pydantic models for all data shapes — no raw dicts passed between stages
- Structured logging via `from src.core.logging import logger` — always include `company=` field
- Never commit secrets — use `.env` (gitignored), reference `.env.example` for new vars
- Ruff + mypy must pass before merge; run `pre-commit install` on first checkout

## Active Decisions & Rationale
| Date       | Decision | Reason |
|------------|----------|--------|
| 2026-06-21 | Single repo (monorepo) for all pipeline stages | Shared models, easier refactoring |
| 2026-06-21 | Adapter pattern for CRM integrations | Swap/add CRMs without touching pipeline |
| 2026-06-21 | ABC `DiscoverSource` per data source | Each source independently testable |
| 2026-06-21 | Pydantic v2 strict models | Catch bad data at stage boundaries early |
