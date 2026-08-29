# AI Lead Gen — India

AI-powered lead generation engine that discovers, enriches, scores, and pushes qualified leads for the Indian SME market.

> **Mental model:** a budget-constrained data pipeline that turns "a city + an industry" into scored, CRM-ready sales leads. The clever bits are *signal detection* (SerpAPI Google searches used as a proxy for expensive LinkedIn/paid data) and *India-tuned scoring* (a hiring signal alone is enough to mark a lead WARM).

> 📄 A styled, standalone version of this knowledge transfer lives in [`docs/KNOWLEDGE_TRANSFER.html`](docs/KNOWLEDGE_TRANSFER.html) — open it in a browser for the full walkthrough.

---

## Table of Contents

- [Pipeline](#pipeline)
- [Architecture Detail](#architecture-detail)
- [Real-World Example (End-to-End Walkthrough)](#real-world-example-end-to-end-walkthrough)
- [Scoring Model](#scoring-model)
- [Data Layer](#data-layer)
- [API & Worker](#api--worker)
- [Dashboard](#dashboard)
- [Extensibility Patterns](#extensibility-patterns)
- [SerpAPI Budget](#serpapi-budget)
- [Project Layout](#project-layout)
- [Quick Start](#quick-start)
- [Running Everything](#running-everything)
- [Environment Variables](#environment-variables)
- [Coding Standards](#coding-standards)
- [Current Status & Gaps](#current-status--gaps)
- [Tech Stack](#tech-stack)

---

## Pipeline

```
Discover → Enrich → Detect → Score → Push → Trigger → Learn
```

| Stage | What it does |
|-------|-------------|
| Discover | Find companies via SerpAPI Google Local (MCA, Udyam, IndiaMART stubs ready) |
| Enrich | Detect hiring + funding signals via Google Search |
| Detect | 5 buying signals: hiring, funding, expansion, SEO weakness, running ads |
| Score | Weighted scoring → HOT (70+) / WARM (30-69) / COLD (<30) |
| Push | Notion (active), Salesforce/HubSpot/Zoho (stubs) |
| Trigger | Outreach automation based on lead category |
| Learn | Feedback loop (won/lost) retrains scoring model *(not yet built)* |

---

## Architecture Detail

Orchestrated by `src/pipeline.py` — **async, budget-aware** (`enrich_limit`), with **per-company error isolation** (the `StageResult` pattern means one bad company never crashes a run).

| Stage | Module | What happens |
|-------|--------|--------------|
| **1. Discover** | `src/discover/google_business.py` | SerpAPI `google_local` engine searches Indian metros across industries. Filters out enterprises (skips >500 reviews). ~20 companies/city. |
| **2a. Enrich (Free)** | `src/enrich/seo_check.py` | HTML SEO score 0–100: title, meta, H1, mobile, HTTPS, OpenGraph, structured data. Detects Meta Pixel. No API cost. |
| **2b. Enrich (Paid)** | `src/enrich/enricher.py` | 4 SerpAPI Google searches per company: hiring, funding, expansion, ads. Returns evidence text + source URLs. |
| **3. Detect** | `src/detect/signals.py` | Converts enrichment into 5 boolean signals, each with a score contribution + evidence. |
| **4. Score** | `src/score/scorer.py` | Weighted sum (capped at 100) → HOT / WARM / COLD. |
| **4b. AI Summary** | `src/score/ai_summary.py` | OpenAI `gpt-4o-mini` writes a 2–3 sentence sales insight. Template fallback if no API key. |
| **5. Push** | `src/push/notion.py` | Creates rich Notion pages for HOT/WARM leads (headings, signals, AI summary, status). |
| **6. Trigger** | `src/trigger/outreach.py` | Routes leads by category; records feedback (won/lost/no_reply/meeting_booked) to DB. |
| **7. Learn** | *not built* | Feedback is recorded, but retraining scoring weights from win/loss data is not yet implemented. |

---

## Real-World Example (End-to-End Walkthrough)

Here's a single company flowing through the entire pipeline. Say the operator runs the pipeline for **industry = "software company", city = "Chennai"**.

```bash
PYTHONPATH=. python -m src.pipeline
```

### Stage 1 — Discover
SerpAPI `google_local` returns Chennai software companies. One result:

```json
{
  "name": "Zappian Technologies",
  "website": "https://zappiantech.com",
  "industry": "software company",
  "location": "Chennai, Tamil Nadu",
  "rating": 4.6,
  "reviews": 38,
  "source": "google_local"
}
```
> ✅ Kept — 38 reviews is under the 500-review enterprise cutoff, so it's treated as an SME lead. Upserted into `companies` (dedup on `domain` = `zappiantech.com`).

### Stage 2a — Enrich (Free, SEO)
`seo_check.py` fetches the homepage HTML and scores it:

```json
{ "seo_score": 41, "mobile_friendly": false, "has_meta_pixel": true }
```
> Score 41 (< 50) → an **SEO weakness** exists. Meta Pixel present → they run ads.

### Stage 2b — Enrich (Paid, SerpAPI Google Search)
4 targeted searches return evidence:

```json
{
  "is_hiring": true,
  "hiring_evidence": "3 open roles on LinkedIn: 'Senior React Developer', 'DevOps Engineer'...",
  "hiring_url": "https://linkedin.com/jobs/zappian-technologies",
  "is_funded": false,
  "funding_evidence": "No funding/contract news found",
  "is_expanding": true,
  "expansion_evidence": "Press: 'Zappian opens second office in Coimbatore'",
  "expansion_url": "https://newssite.in/zappian-coimbatore-office",
  "running_ads": true,
  "ads_evidence": "Meta Pixel detected + Google Ads snippet found",
  "seo_evidence": "Weak title tag, no structured data, not mobile-friendly"
}
```

### Stage 3 — Detect
`detect()` converts enrichment into 5 boolean signals with score contributions:

| Signal | Triggered? | Contribution | Evidence |
|--------|:---:|:---:|----------|
| hiring | ✅ | **30** | 3 open engineering roles on LinkedIn |
| funding | ❌ | 0 | No funding/contract news found |
| expansion | ✅ | **15** | New office in Coimbatore |
| seo_weakness | ✅ | **20** | SEO score 41 (< 50) |
| running_ads | ✅ | **10** | Meta Pixel + Google Ads detected |

### Stage 4 — Score
Weighted sum: `30 + 0 + 15 + 20 + 10 = 75` (capped at 100).

```
75 ≥ 70  →  category = HOT 🔥
```

### Stage 4b — AI Summary
`gpt-4o-mini` (or template fallback) writes the sales insight:

> *"Zappian Technologies is actively hiring engineers and just opened a second office in Coimbatore — clear growth signals. Their weak website SEO (score 41) is a concrete pain point you can lead with. They already spend on ads, so budget exists. Reach out now."*

### Stage 5 — Push
Because it's HOT, a rich **Notion page** is created with the score, category badge, each signal with its evidence + source link, and the AI summary. Written to `scored_leads` (upsert on `company_id`).

### Stage 6 — Trigger
The lead is routed by category. HOT → high-priority outreach action *(currently logs; SendGrid/Slack are planned)*.

### Stage 7 — Learn (feedback loop)
Later, the sales rep marks the outcome from the dashboard:

```http
POST /api/leads/{id}/feedback
{ "outcome": "meeting_booked" }
```
> Written to the `feedback` table. Today this data is collected for analysis; the future retraining step will use win/loss outcomes to adjust the scoring weights.

**Net result:** one SerpAPI Google Local search + a handful of enrichment searches turned an unknown business name into a **HOT, CRM-ready lead** with a ready-to-send sales angle — all within the free-tier budget.

---

## Scoring Model

Weighted signal sum, capped at 100. Lives in `src/score/scorer.py` (10 passing unit tests).

| Signal | Weight |
|--------|--------|
| Hiring | 30 |
| Funding | 25 |
| SEO Weakness | 20 |
| Expansion | 15 |
| Running Ads | 10 |
| LinkedIn Growth | 10 (proportional) |

**Thresholds:** `HOT ≥ 70` · `WARM ≥ 30` · `COLD < 30`

> WARM was lowered to 30 because in the Indian SME market, a hiring signal alone (=30) is meaningful buying intent.

---

## Data Layer

**PostgreSQL on Neon (cloud)** — no local DB needed. Async SQLAlchemy + Pydantic v2 strict models. Alembic migrations (3 revisions). Upsert logic in `src/core/db_ops.py`; table definitions in `src/core/tables.py`; data models in `src/core/models.py`.

| Table | Key constraint | Dedup |
|-------|---------------|-------|
| `companies` | UNIQUE on `domain` | upsert |
| `enriched_companies` | UNIQUE on `company_id` (FK) | upsert |
| `signals` | UNIQUE on `company_id` (FK) | upsert |
| `scored_leads` | UNIQUE on `company_id` (FK) | upsert |
| `feedback` | many per company (FK) | insert |

---

## API & Worker

FastAPI app in `src/api/app.py` + `src/api/routes/leads.py`. Background jobs via Celery + Redis (`src/worker.py`).

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/api/leads` | GET | List leads — filter by category / industry / min_score + pagination |
| `/api/leads/stats` | GET | Dashboard stats — category counts, signal counts, score distribution |
| `/api/leads/{id}` | GET | Single lead with full enrichment, signals, score, AI summary |
| `/api/leads/{id}/feedback` | POST | Record conversion outcome |
| `/api/pipeline/run` | POST | Trigger the pipeline via Celery |

---

## Dashboard

React + Vite + Tailwind CSS 4 + Recharts, in `dashboard/`. Light/dark theme with localStorage persistence.

| Component | What it does |
|-----------|--------------|
| StatsBar | 5-card grid — total, hot, warm, cold, no-website counts |
| Charts | Pie (category distribution), bar (signal counts), histogram (score distribution) |
| NetworkGraph | Force-directed graph: companies ↔ industries ↔ signals |
| LeadsTable | Filterable / searchable table with signal chips + category badges |
| LeadDetail | Slide-in panel: score, AI summary, signal evidence with source links, feedback buttons |
| Header + ThemeContext | Brand, refresh, dark/light toggle persisted in localStorage |

---

## Extensibility Patterns

Built around swap-in abstractions so new sources/CRMs can be added without touching the pipeline.

- **`DiscoverSource` ABC** (`src/discover/sources.py`) — each source is independently testable. Active: `GoogleBusinessSource`. Stubs: `MCASource`, `UdyamSource`, `IndiaMARTSource`, `LinkedInSource`.
- **`CRMAdapter` ABC** (`src/push/crm.py`) — swap/add CRMs without touching the pipeline. Active: Notion. Stubs: `SalesforceAdapter`, `HubSpotAdapter`, `ZohoAdapter`.

---

## SerpAPI Budget

The main operational constraint. Free plan = **100 searches/month**. Budget gate lives in `pipeline.py` via `enrich_limit`.

- **Discovery:** 1 credit per industry + city
- **Enrichment:** 2+ credits per company (only companies *with websites* get enriched)

---

## Project Layout

```
src/
  api/            FastAPI app + routes (/leads, /stats, /feedback)
  core/           config, models, db, db_ops (upserts), logging, tables
  discover/       Google Business via SerpAPI (google_local engine)
  enrich/         hiring + funding signal detection + SEO check
  detect/         5 buying signals
  score/          weighted scoring + AI summary
  push/           Notion adapter (active) + CRM stubs
  trigger/        outreach automation + feedback loop (DB write)
  pipeline.py     orchestrates all stages, budget-aware
  worker.py       Celery task definitions
dashboard/        React + Vite + Tailwind + Recharts (light/dark theme)
infra/docker/     Dockerfile, docker-compose.yml (redis + app + worker)
migrations/       Alembic (5 tables)
tests/            pytest (scorer tests passing)
docs/             PROJECT_STATUS.md, KNOWLEDGE_TRANSFER.html, presentation.html
.github/          CI workflow (lint → mypy → pytest → docker build)
```

### File-by-File Reference

Every source file, what it does, and the key symbols inside it — so a new developer knows exactly where to look.

**`src/` root**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `pipeline.py` | The orchestrator. Loops over discovery sources, applies the budget gate, and runs each company through enrich → detect → score → summary → push → trigger. Never crashes on one bad company. | `run_pipeline(enrich_limit=20)`, `_process_company()`, `_domain()` |
| `worker.py` | Celery task wrapper so the pipeline can be triggered async via the API. | `run_pipeline_task` |

**`src/core/` — shared foundation (no business logic)**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `config.py` | Loads all settings/secrets from `.env` via Pydantic Settings. Single source of truth for thresholds & API keys. | `Settings`, `settings` (singleton) |
| `models.py` | Pydantic v2 data shapes passed between stages. **Read this first** to understand the data flow. | `Company`, `EnrichedCompany`, `Signals`, `SignalEvidence`, `ScoredLead`, `LeadCategory`, `StageResult` |
| `tables.py` | SQLAlchemy ORM table definitions (the 5 DB tables). | `CompanyRow`, `EnrichedCompanyRow`, `SignalsRow`, `ScoredLeadRow`, `FeedbackRow` |
| `database.py` | Async SQLAlchemy engine + session factory. | `Base`, `AsyncSessionLocal`, `get_db()` |
| `db_ops.py` | All DB writes — idempotent upserts (dedup) + feedback insert. | `upsert_company`, `upsert_enriched`, `upsert_signals`, `upsert_scored_lead`, `insert_feedback` |
| `logging.py` | Structured JSON logging setup (structlog). | `configure_logging()`, `logger` |

**`src/discover/` — Stage 1**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `sources.py` | `DiscoverSource` ABC + the registry of sources the pipeline iterates. Only Google is implemented; the rest raise `NotImplementedError`. | `DiscoverSource`, `GoogleBusinessSource`, `MCASource`/`UdyamSource`/`IndiaMARTSource`/`LinkedInSource` (stubs), `SOURCES` |
| `google_business.py` | Actual SerpAPI `google_local` calls. Holds the hardcoded `INDUSTRIES` + `CITIES`, filters out enterprises, parses results into `Company`. | `fetch_google_businesses()`, `_search()`, `_is_enterprise()`, `_parse()`, `INDUSTRIES`, `CITIES` |

**`src/enrich/` — Stage 2**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `seo_check.py` | Free HTML-based SEO scoring (0–100) + Meta Pixel detection. Always runs. | `check_seo()` |
| `enricher.py` | Paid SerpAPI enrichment — 4 Google searches (hiring, funding, expansion, ads). Skips SerpAPI if no website or no budget. | `enrich()`, `EnrichResult`, `_google_search()`, `_detect_hiring/_funding/_expansion/_ads()` |

**`src/detect/` — Stage 3**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `signals.py` | Turns `EnrichResult` into 5 boolean `Signals` + `SignalEvidence` (with score contribution + source URL). | `detect()` |

**`src/score/` — Stage 4**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `scorer.py` | Applies `WEIGHTS`, caps at 100, assigns HOT/WARM/COLD using thresholds from config. | `score()`, `WEIGHTS`, `_ai_summary()` (template fallback) |
| `ai_summary.py` | OpenAI `gpt-4o-mini` sales-insight generator; template fallback when no API key. | `generate_summary()`, `_fallback()` |

**`src/push/` — Stage 5**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `notion.py` | Creates rich Notion pages for HOT/WARM leads. | `push_to_notion()`, `_heading/_text/_divider()` |
| `crm.py` | `CRMAdapter` ABC + the dispatch that routes leads. Salesforce/HubSpot/Zoho are stubs. | `CRMAdapter`, `SalesforceAdapter`/`HubSpotAdapter`/`ZohoAdapter`, `push_lead()` |

**`src/trigger/` — Stage 6**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `outreach.py` | Routes leads by category (currently logs) and records feedback to DB (the Learn hook). | `trigger()`, `_hot/_warm/_cold_actions()`, `record_feedback()` |

**`src/api/` — HTTP layer**

| File | Responsibility | Key symbols |
|------|----------------|-------------|
| `app.py` | FastAPI app, health check, and the pipeline-trigger endpoint. | `health()`, `trigger_pipeline()` |
| `routes/leads.py` | All `/api/leads*` endpoints — list, stats, detail, feedback. | `list_leads()`, `stats()`, `get_lead()`, `feedback()`, `_lead_dict()` |

**`dashboard/src/` — React frontend**

| Path | Responsibility |
|------|----------------|
| `main.jsx` / `App.jsx` | App entry + root layout / data fetching. |
| `api.js` | Fetch wrapper for the backend `/api/leads*` endpoints. |
| `components/StatsBar.jsx` | 5-card summary grid. |
| `components/Charts.jsx` | Pie + bar + histogram (Recharts). |
| `components/NetworkGraph.jsx` | Force-directed companies ↔ industries ↔ signals graph. |
| `components/LeadsTable.jsx` | Filterable/searchable lead table. |
| `components/LeadDetail.jsx` | Slide-in detail panel + feedback buttons. |
| `components/Header.jsx` | Brand, refresh, theme toggle. |
| `context/ThemeContext.jsx` | Light/dark theme provider (localStorage). *(Note: a duplicate `src/ThemeContext.jsx` exists — safe to consolidate.)* |

**Project root / config**

| File | Responsibility |
|------|----------------|
| `pyproject.toml` | Python deps (prod + dev), ruff & mypy config. |
| `alembic.ini` + `migrations/` | DB migration config + 3 revision scripts. |
| `.env` / `.env.example` | Secrets (gitignored) / onboarding template. |
| `.pre-commit-config.yaml` | ruff + mypy pre-commit hooks. |
| `infra/docker/` | `Dockerfile` + `docker-compose.yml` (app + worker + redis). |
| `.github/workflows/ci.yml` | CI: lint → mypy → pytest → docker build. |

> **Where to start reading:** `core/models.py` (data shapes) → `pipeline.py` (the flow) → then whichever stage you're touching.

---

## Quick Start

```bash
# Clone
git clone https://github.com/vpsathish05/ai-lead-gen.git
cd ai-lead-gen

# Setup
cp .env.example .env   # fill in your keys
uv venv .venv --python 3.11
source .venv/bin/activate
uv pip install -e ".[dev]"
pre-commit install

# Database
alembic upgrade head

# Dashboard deps
cd dashboard && npm install && cd ..
```

---

## Running Everything

```bash
# API
PYTHONPATH=. uvicorn src.api.app:app --host 0.0.0.0 --port 8000
# → http://localhost:8000  (docs at /docs)

# Dashboard
cd dashboard && npm run dev
# → http://localhost:5173

# Pipeline (standalone: discover + enrich + score + push)
PYTHONPATH=. python -m src.pipeline

# Worker + Redis (Docker Compose)
cd infra/docker && docker compose up

# Tests / lint / types
pytest
ruff check .
mypy src
```

> On Windows PowerShell, `VAR=value cmd` is a bash-ism — set `$env:PYTHONPATH="."` on its own line instead.

---

## Environment Variables

See `.env.example` for all required keys:

| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | Neon PostgreSQL connection (`postgresql+asyncpg://...`) |
| `REDIS_URL` | Redis for the Celery task queue |
| `SERPAPI_KEY` | Google Local + Google Search (free 100/month) |
| `NOTION_TOKEN` + `NOTION_LEADS_DB` | Push HOT/WARM leads as Notion pages |
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | AI summaries (optional — template fallback if empty) |
| `SENTRY_DSN` | Error reporting (optional) |
| `SALESFORCE_*` / `HUBSPOT_API_KEY` / `ZOHO_*` | CRM adapters (stubs — optional) |
| `HOT_LEAD_THRESHOLD` / `WARM_LEAD_THRESHOLD` | Score cutoffs (env override for tuning) |

> **Never commit `.env`** — it is gitignored. Add new variables to `.env.example` (without values) to keep onboarding reproducible.

---

## Coding Standards

- async/await throughout — no blocking I/O in pipeline stages
- Pydantic models between stages — no raw dicts
- Structured logging via `from src.core.logging import logger` with a `company=` field
- Secrets only in `.env`; document new vars in `.env.example`
- Ruff + mypy must pass before merge; run `pre-commit install` on first checkout

---

## Current Status & Gaps

**Done end-to-end:** all 6 active pipeline stages, FastAPI API, React dashboard, Neon DB, Docker, GitHub Actions CI, scorer tests. Last run: 58 companies (Chennai + Mumbai, IT + Manufacturing), 4 WARM / 54 COLD.

**Not yet built:**

| Area | Status |
|------|--------|
| Learn / retraining — feedback collected but weights never retrained | Not built |
| Extra discovery sources (MCA, Udyam, IndiaMART, LinkedIn) | Stubs only |
| CRM adapters beyond Notion (Salesforce, HubSpot, Zoho) | Stubs only |
| Outreach automation (email / Slack / nurture / retargeting) | Logs only |
| Production readiness (auth, rate limiting, TLS, Prometheus) | Not implemented |
| Multi-city expansion | Hardcoded (config change) |

**Recommended next steps (priority order):** auth + rate limiting → multi-city expansion → Slack alerts for HOT leads → integration tests → CI/CD deploy → Salesforce/HubSpot adapter → email outreach → ML retraining → monitoring/alerting → Kubernetes deploy.

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.11, FastAPI, SQLAlchemy (async), Celery |
| Database | PostgreSQL (Neon cloud), Alembic migrations |
| Data | SerpAPI (Google Local + Google Search) |
| Frontend | React, Vite, Tailwind CSS 4, Recharts |
| Push | Notion API, CRM adapters |
| CI | GitHub Actions, Ruff, mypy, pytest |

---

## License

Private — @vpsathish05
