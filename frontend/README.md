# AI Sales — Lead Generation UI

React + Vite + TypeScript + Tailwind dashboard for the lead-gen backend.

## What it does

- **New Campaign** form — Apollo filters, qualification rules (revenue/headcount
  bands, competitor & existing-customer exclusions), ICP description + case study
  that guide the AI analyst.
- **Campaign list** — live status + progress (polls every 4s) with qualified /
  review / rejected counts.
- **Campaign detail** — leads by tier with fit score, and an expandable **"Why?"**
  panel showing the AI's reasoning, matched criteria, and red flags.
- **Export to Excel** — triggers the backend export and downloads the `.xlsx`.

## Run

```bash
npm install
npm run dev      # http://localhost:5173  (proxies /api -> http://localhost:8000)
```

Make sure the backend (`uvicorn app.main:app`) is running on port 8000.

## Build

```bash
npm run build    # tsc + vite build -> dist/
```
