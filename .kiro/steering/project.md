# AI Lead Gen — Project Steering

## What This Project Is
AI-powered lead generation engine for the Indian market.
Pipeline: Discover → Enrich → Detect → Score → Push → Trigger → Learn (feedback loop).

## Repo
https://github.com/vpsathish05/ai-lead-gen

## Stack
- **Backend:** Python 3.11, FastAPI, SQLAlchemy (async), Alembic, Celery
- **Database:** PostgreSQL on Neon (cloud), Redis for task queue
- **AI/ML:** OpenAI + Anthropic (future), weighted scoring model with feedback retraining
- **Data Sources:** SerpAPI (Google Local + Google Search for hiring/funding signals)
- **Push:** Notion API (active), CRM adapters (Salesforce/HubSpot/Zoho — stubs ready)
- **Frontend:** React (Vite), Tailwind CSS 4, Recharts, Lucide icons
- **Observability:** structlog (JSON in prod), Sentry, Prometheus
- **Infra:** Docker Compose, GitHub Actions CI

## Project Layout
```
src/
  api/            FastAPI app + routes (/leads, /stats, /feedback)
  core/           config, models, db, db_ops (upserts), logging, tables
  discover/       Google Business via SerpAPI (google_local engine)
  enrich/         hiring + funding signal detection via SerpAPI Google Search
  detect/         5 buying signals (hiring, funding, expansion, SEO gap, ads)
  score/          weighted scoring → HOT(70+) / WARM(30-69) / COLD(<30)
  push/           Notion adapter (active) + CRM stubs
  trigger/        outreach automation + feedback loop (DB write)
  pipeline.py     orchestrates all 6 stages, budget-aware (enrich_limit)
  worker.py       Celery task definitions
dashboard/        React + Vite + Tailwind + Recharts (light/dark theme)
infra/docker/     Dockerfile, docker-compose.yml (redis + app + worker)
migrations/       Alembic (5 tables: companies, enriched, signals, scored_leads, feedback)
tests/            pytest (scorer tests passing)
.github/          CI workflow (lint → mypy → pytest → docker build)
```

## Database Schema (Neon PostgreSQL)
- `companies` — UNIQUE on `domain`, dedup via upsert
- `enriched_companies` — UNIQUE on `company_id`, FK → companies
- `signals` — UNIQUE on `company_id`, FK → companies
- `scored_leads` — UNIQUE on `company_id`, FK → companies
- `feedback` — multiple per company (win/loss/no_reply), FK → companies

## Scoring Weights (current)
| Signal | Weight |
|--------|--------|
| Hiring | 30 |
| Funding | 25 |
| SEO Weakness | 20 |
| Expansion | 15 |
| Running Ads | 10 |
| LinkedIn Growth | 10 (proportional) |

Thresholds: HOT ≥ 70, WARM ≥ 30, COLD < 30

## SerpAPI Budget
- Free plan: 100 searches/month
- Discovery: 1 credit per industry+city
- Enrichment: 2 credits per company (hiring search + funding search)
- Budget gate in pipeline: `enrich_limit` parameter, only enriches companies with websites

## How to Run
```bash
# API (WSL):
cd "/mnt/d/S A T H I S H/AI/lead_gen"
PYTHONPATH=. .venv/bin/uvicorn src.api.app:app --host 0.0.0.0 --port 8000

# Dashboard (WSL):
cd "/mnt/d/S A T H I S H/AI/lead_gen/dashboard"
npm run dev
# → http://localhost:5173
```

## Coding Standards
- All new modules follow existing patterns in src/
- async/await throughout; no blocking I/O in pipeline stages
- Pydantic models for all data shapes — no raw dicts between stages
- Structured logging via `from src.core.logging import logger` — include `company=` field
- Never commit secrets — use `.env` (gitignored), reference `.env.example` for new vars
- Ruff + mypy must pass before merge; run `pre-commit install` on first checkout

## Active Decisions & Rationale
| Date | Decision | Reason |
|------|----------|--------|
| 2026-06-21 | Monorepo for all pipeline stages | Shared models, easier refactoring |
| 2026-06-21 | Adapter pattern for CRM | Swap/add CRMs without touching pipeline |
| 2026-06-21 | `DiscoverSource` ABC per data source | Each source independently testable |
| 2026-06-21 | Pydantic v2 strict models | Catch bad data at stage boundaries |
| 2026-06-21 | Neon PostgreSQL (cloud) | No local DB setup, accessible from anywhere |
| 2026-06-21 | SerpAPI over LinkedIn API | LinkedIn locked down; SerpAPI free tier sufficient |
| 2026-06-21 | Notion as first CRM | No paid CRM needed; push leads as pages |
| 2026-06-21 | WARM threshold = 30 | In Indian SME market, hiring signal alone = meaningful intent |
| 2026-06-21 | React + Tailwind dashboard | Full custom control, feedback loop in UI, light/dark theme |
