# AI Lead Gen — Project Status

> Last updated: 2026-08-14

---

## Completed

### Pipeline Stages (All Working End-to-End)

| Stage | Module | What It Does |
|-------|--------|--------------|
| Discover | `src/discover/google_business.py` | SerpAPI `google_local` — searches Indian metros (Chennai) for 4 industries. Enterprise filtering (skips >500 reviews). |
| Enrich (Free) | `src/enrich/seo_check.py` | HTML-based SEO scoring (0–100). Checks title, meta, H1, mobile, HTTPS, OG, structured data. Detects Meta Pixel. |
| Enrich (Paid) | `src/enrich/enricher.py` | 4 SerpAPI Google searches per company — hiring, funding, expansion, ads. Returns evidence + source URLs. |
| Detect | `src/detect/signals.py` | 5 boolean signals: hiring, funding, expansion, seo_weakness, running_ads. Each with score contribution + evidence. |
| Score | `src/score/scorer.py` | Weighted scoring (max 100). HOT ≥70, WARM ≥30, COLD <30. |
| AI Summary | `src/score/ai_summary.py` | OpenAI gpt-4o-mini generates 2–3 sentence sales insight. Template fallback if no API key. |
| Push | `src/push/notion.py` | Creates rich Notion pages for HOT/WARM leads (headings, signals, AI summary, status). |
| Trigger | `src/trigger/outreach.py` | Routes leads by category. Records feedback (won/lost/no_reply/meeting_booked) to DB. |

### Pipeline Orchestrator

- `src/pipeline.py` — async, budget-aware (`enrich_limit`), graceful per-company error handling.
- Runs all 6 stages in sequence for each discovered company.
- Can be triggered via API or run standalone.

### API (FastAPI)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/api/leads` | GET | List leads with filtering (category, industry, min_score) + pagination |
| `/api/leads/stats` | GET | Dashboard stats — category counts, signal counts, score distribution |
| `/api/leads/{id}` | GET | Single lead with full enrichment, signals, score, AI summary |
| `/api/leads/{id}/feedback` | POST | Record conversion outcome |
| `/api/pipeline/run` | POST | Trigger pipeline via Celery |

### Data Layer

- 5 PostgreSQL tables on Neon (cloud): `companies`, `enriched_companies`, `signals`, `scored_leads`, `feedback`
- Unique constraints + upserts (dedup on domain/company_id)
- Alembic migrations (3 revisions applied)
- Async SQLAlchemy + Pydantic v2 strict models throughout

### Background Worker

- Celery + Redis — single `run_pipeline` task triggered by API.

### Dashboard (React + Vite + Tailwind)

| Component | What It Does |
|-----------|--------------|
| StatsBar | 5-card grid — total, hot, warm, cold, no-website counts |
| Charts (Pie) | HOT/WARM/COLD distribution donut chart |
| Charts (Bar) | Signal counts per type |
| Charts (Histogram) | Score distribution, color-coded by threshold |
| NetworkGraph | Force-directed graph — companies ↔ industries ↔ signals |
| LeadsTable | Filterable, searchable, clickable table with signal chips + badges |
| LeadDetail | Slide-in panel — score, AI summary, signal evidence with source links, feedback buttons |
| Header | Brand, refresh button, dark/light theme toggle |
| ThemeContext | Light/dark mode with localStorage persistence |

### CI/CD & Infra

- GitHub Actions workflow: lint (ruff) → type check (mypy) → test (pytest) → Docker build
- Docker Compose: app + worker + redis
- Pre-commit hooks configured
- `.env.example` for onboarding

### Tests

- 10 unit tests for scorer (all passing) — covers cold/warm/hot thresholds, signal combos, score cap, AI summary.

---

## Not Completed

### Additional Discovery Sources

| Source | Purpose | Effort |
|--------|---------|--------|
| MCA (Ministry of Corporate Affairs) | Open data — new company registrations | Medium |
| Udyam Registration Portal | MSME registrations by industry/location | Medium |
| IndiaMART Lead API | Active B2B buyers/sellers | Medium |
| LinkedIn Company Search | Company growth signals, employee count | Hard (API restrictions) |

### CRM Integrations

| CRM | Status | Effort |
|-----|--------|--------|
| Notion | Done | — |
| Salesforce | Adapter stub exists | Medium |
| HubSpot | Adapter stub exists | Medium |
| Zoho CRM | Adapter stub exists | Medium |

### Outreach Automation (Trigger Stage)

| Action | Status | Effort |
|--------|--------|--------|
| Email (SendGrid/SES) for HOT leads | Just logs | Medium |
| Slack notification on HOT lead | Just logs | Easy |
| Nurture email sequence for WARM | Just logs | Medium |
| Retargeting audience push (Meta/Google Ads) | Just logs | Hard |
| Auto re-evaluation scheduler for COLD | Just logs | Easy |

### ML Feedback Loop (Retraining)

| Task | Status | Effort |
|------|--------|--------|
| Collect feedback data from DB | Feedback recording works | — |
| Retrain scoring weights from win/loss data | Not built | Hard |
| A/B test new weights vs. current | Not built | Hard |
| Auto-deploy winning model | Not built | Hard |

### Testing

| Type | Status | Effort |
|------|--------|--------|
| Unit tests (scorer) | 10 tests passing | Done |
| Unit tests (other modules) | Not written | Medium |
| Integration tests (API + DB) | Empty directory | Medium |
| End-to-end pipeline test (mock SerpAPI) | Not written | Medium |
| Dashboard component tests | Not written | Medium |

### Production Readiness

| Item | Status | Effort |
|------|--------|--------|
| Rate limiting on API | Not implemented | Easy |
| Authentication (API keys / OAuth) | Not implemented | Medium |
| HTTPS / TLS termination | Not configured | Easy (reverse proxy) |
| Database connection pooling tuning | Using defaults | Easy |
| Error alerting (Sentry setup) | Config exists, not verified live | Easy |
| Prometheus metrics export | Not implemented | Medium |
| Graceful shutdown / health probes for K8s | Not implemented | Easy |
| Log aggregation (CloudWatch / ELK) | Not configured | Medium |
| Secrets management (AWS SSM / Vault) | Using .env file only | Medium |
| Auto-scaling (K8s HPA or cloud functions) | Not configured | Hard |
| Database backups / point-in-time recovery | Neon handles this, but no verification | Easy |
| Multi-city / multi-market expansion | Hardcoded to Chennai + 4 industries | Easy (config change) |
| SerpAPI budget monitoring / alerts | Budget gate exists, no alerting | Easy |
| CI/CD deploy stage (staging → prod) | Build only, no deploy | Medium |
| Domain + DNS + CDN for dashboard | Not configured | Easy |
| Docker image registry (ECR/GHCR) | Not configured | Easy |

---

## Recommended Next Steps (Priority Order)

1. **Auth + Rate Limiting** — protect the API before going live.
2. **Multi-city expansion** — config change to unlock more leads from existing pipeline.
3. **Slack notification for HOT leads** — quick win, immediate value.
4. **Integration tests** — prevent regressions as the system grows.
5. **CI/CD deploy pipeline** — staging environment + automated deploys.
6. **Salesforce/HubSpot adapter** — unlock paid CRM users.
7. **Email outreach (SendGrid)** — automate follow-up for HOT leads.
8. **ML feedback retraining** — improve scoring accuracy over time.
9. **Monitoring + Alerting** — Prometheus, Sentry, budget alerts.
10. **Kubernetes / cloud deploy** — auto-scaling, health probes, production infra.
