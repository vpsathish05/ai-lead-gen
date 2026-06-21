# AI Lead Gen — India

AI-powered lead generation engine that discovers, enriches, scores, and pushes qualified leads for the Indian market.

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
| Learn | Feedback loop (won/lost) retrains scoring model |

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

# Run API
PYTHONPATH=. uvicorn src.api.app:app --host 0.0.0.0 --port 8000

# Run Dashboard
cd dashboard && npm install && npm run dev
# → http://localhost:5173

# Run Pipeline (discovers + enriches + scores + pushes)
PYTHONPATH=. python -m src.pipeline
```

## Dashboard

Professional React dashboard with:
- Lead table with HOT/WARM/COLD filters and search
- Score distribution, signal breakdown, category funnel charts
- Lead detail panel with AI summary and feedback buttons
- Light/dark theme toggle

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.11, FastAPI, SQLAlchemy (async), Celery |
| Database | PostgreSQL (Neon cloud), Alembic migrations |
| Data | SerpAPI (Google Local + Google Search) |
| Frontend | React, Vite, Tailwind CSS 4, Recharts |
| Push | Notion API, CRM adapters |
| CI | GitHub Actions, Ruff, mypy, pytest |

## Environment Variables

See `.env.example` for all required keys:
- `DATABASE_URL` — Neon PostgreSQL connection
- `SERPAPI_KEY` — Google search (free 100/month)
- `NOTION_TOKEN` + `NOTION_LEADS_DB` — Lead push
- `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` — AI summaries (future)

## License

Private — @vpsathish05
