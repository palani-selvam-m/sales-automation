# AI Sales — Lead Generation & Qualification (Backend)

Apollo-sourced lead generation with an **AI analyst** that automates the sales
team's manual website-research-and-qualify step. See
`../lead-generation-technical-plan.md` for the full design.

## Pipeline

```
POST /campaigns → fetch_apollo_leads → rule_prefilter → analyze_campaign → export_to_excel
```

1. **fetch_apollo_leads** — Apollo people search, grouped into companies + contacts
2. **rule_prefilter** — cheap firmographic gate (Buckets A + E); rejects obvious no's
3. **analyze_campaign** — per passing lead: fetch website (httpx + trafilatura) →
   Claude scores business fit (B) + intent (C) → combine with A + D → tier
4. **export_to_excel** — QUALIFIED + REVIEW leads to an `.xlsx` with reasoning

## Stack

FastAPI · SQLAlchemy 2.0 (async) · PostgreSQL 16 · Redis 7 + arq ·
Apollo.io API · Claude (`claude-opus-4-8`) · httpx + trafilatura · rapidfuzz

Clean architecture: `domain/` (pure) ← `application/` (use cases) ←
`infrastructure/` (Apollo, website, Claude, DB, workers) / `interface/` (FastAPI).

## Run (Docker)

```bash
cp .env.example .env        # fill APOLLO_API_KEY + ANTHROPIC_API_KEY
docker compose up --build   # api :8000, worker, postgres :5432, redis :6379
docker compose exec api alembic upgrade head
```

Open http://localhost:8000/docs for the API, http://localhost:8000/health for a ping.

## Run (local, without Docker)

```bash
pip install -e ".[dev]"
# start postgres + redis yourself, then:
alembic upgrade head
uvicorn app.main:app --reload
arq app.infrastructure.workers.settings.WorkerSettings   # separate terminal
```

## Test

```bash
pytest                      # full suite (needs dev deps)
pytest tests/unit           # pure-logic tests, no DB/network
```

## Key endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/campaigns` | Create a campaign + start the pipeline |
| GET  | `/api/v1/campaigns` | List campaigns |
| GET  | `/api/v1/campaigns/{id}` | Status + progress counters |
| GET  | `/api/v1/campaigns/{id}/leads?tier=qualified` | Leads by tier, with analysis |
| POST | `/api/v1/campaigns/{id}/export` | Build the Excel export |
| GET  | `/api/v1/campaigns/{id}/export/download` | Download the `.xlsx` |
