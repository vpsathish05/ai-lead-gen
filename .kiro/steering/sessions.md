---
inclusion: manual
---

# Session Log

> **How to use:** At the start of each working session, add a new entry below.
> Record decisions made, blockers, and who said what so any session (human or AI) can pick up exactly where we left off.
> Tag entries with `[DECISION]`, `[BLOCKER]`, `[TODO]`, or `[DONE]`.

---

## Session 001 — 2026-06-21

**Participants:** @vpsathish05, Kiro

**Goal:** Bootstrap project → first real pipeline run → dashboard.

**What happened:**
- [DONE] Created monorepo structure with 6 pipeline stage packages
- [DONE] `pyproject.toml` with all prod + dev dependencies (pinned versions)
- [DONE] Core modules: config, logging, database, models, tables, db_ops
- [DONE] All 6 pipeline stage implementations with real logic
- [DONE] pipeline.py wires Discover → Enrich → Detect → Score → Push → Trigger
- [DONE] Docker Compose (redis + app + worker), GitHub Actions CI
- [DONE] Neon PostgreSQL connected — 5 tables created via Alembic
- [DONE] Upsert logic (dedup on domain) for all pipeline stages
- [DONE] StageResult pattern — pipeline never crashes on one bad company
- [DONE] SerpAPI Google Local integration (discover 20 companies per city)
- [DONE] SerpAPI Google Search for hiring + funding signal enrichment
- [DONE] Notion push (leads auto-create pages with AI summary)
- [DONE] 9-expert review (CTO, CEO, AI, Data, DevOps, QA, Security, Sales, Engineering)
- [DONE] Scorer tests (10/10 passing)
- [DONE] Scoring weight recalibration (HOT≥70, WARM≥30)
- [DONE] FastAPI leads API (list, stats, detail, feedback)
- [DONE] React dashboard with Tailwind, Recharts, light/dark theme
- [DONE] Chennai real run: 20 IT companies discovered, 5 enriched (SerpAPI), 4 WARM leads identified
- [DONE] Removed test record from DB

**Decisions made:**
- [DECISION] Neon PostgreSQL as cloud DB (no local postgres needed)
- [DECISION] SerpAPI free tier (100/month) — budget gate: only enrich companies with websites, max 20/run
- [DECISION] Notion as first CRM push target (no paid CRM subscription needed)
- [DECISION] WARM threshold lowered to 30 (hiring alone = intent in Indian SME market)
- [DECISION] Scoring weights: Hiring=30, Funding=25, SEO=20, Expansion=15, Ads=10
- [DECISION] React + Tailwind + Recharts for dashboard (full custom, light/dark)
- [DECISION] LinkedIn API not viable (locked down) — use SerpAPI Google Search instead

**Current state:**
- 58 companies in DB (Chennai IT + Manufacturing, Mumbai IT + Manufacturing)
- 4 WARM leads, 54 COLD leads
- 229 SerpAPI credits remaining
- Dashboard running at localhost:5173, API at localhost:8000

**Next session should:**
- [ ] Add expansion signal detection (SerpAPI news search)
- [ ] Implement actual website SEO analysis (Playwright/Lighthouse or free API)
- [ ] Add pagination to leads API + table
- [ ] Add export-to-CSV button in dashboard
- [ ] Commit + push to GitHub (needs token setup)
- [ ] Deploy API + dashboard (Render.com free tier or Railway)
- [ ] Wire first email outreach (SendGrid free tier for HOT leads)

---

<!-- TEMPLATE — copy for each new session

## Session NNN — YYYY-MM-DD

**Participants:** @username, Kiro

**Goal:**

**What happened:**

**Decisions made:**

**Next session should:**

-->
