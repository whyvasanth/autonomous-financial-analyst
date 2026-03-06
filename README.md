# Autonomous Financial Analyst (Multi-Agent System)

Production-style full-stack project that analyzes a stock ticker and generates an evidence-backed investment memo using free data sources.

## Project Overview

This system combines:
- **SEC EDGAR** for filings and company facts
- **GDELT** for recent news coverage
- **yfinance** for market/price analytics
- **RAG (FAISS + sentence-transformers)** for retrieval with citations
- **Multi-agent orchestration** for deterministic report generation
- **FastAPI + Next.js dashboard** for end-to-end user workflow

If no live LLM API key is provided, the app still runs fully in deterministic mock mode.

## Architecture (Text Diagram)

```text
[Next.js UI]
   |  POST /analyze (ticker, days)
   v
[FastAPI API Layer]
   -> [Background Orchestrator]
        -> Filings Agent -> SEC Service (ticker map, filings, company facts)
        -> News Agent    -> GDELT Service
        -> Market Agent  -> yfinance Service
        -> RAG Agent     -> chunk -> embed -> FAISS retrieve
        -> Decision Agent (BUY/HOLD/SELL memo synthesis)
        -> Verifier Agent (schema + citation + numeric checks)
        -> Local Storage (JSON reports)
   | 
   -> GET /report/{run_id}, /history, /report/{run_id}/sources
```

## Multi-Agent Design

1. **Filings Agent**
- Pulls latest 10-K / 10-Q
- Extracts section excerpts and key facts
- Normalizes revenue / net income / EPS when available

2. **News Agent**
- Pulls relevant headlines from GDELT
- Deduplicates stories
- Groups coverage into themes/topics

3. **Market Agent**
- Pulls historical prices from yfinance
- Computes returns, SMAs, volatility, trend signal

4. **RAG Agent**
- Chunks filing/news/market text
- Embeds chunks with sentence-transformers (or deterministic fallback)
- Stores + retrieves with FAISS (or cosine fallback)

5. **Decision Agent**
- Combines agent outputs
- Produces structured investment memo with recommendation and confidence

6. **Verifier Agent**
- Validates schema and citation references
- Flags missing citation mappings or metric issues

## Folder Structure

```text
autonomous-financial-analyst/
  backend/
    app/
      agents/
      api/
      rag/
      schemas/
      services/
      storage/
      utils/
      config.py
      container.py
      main.py
    data/reports/
    requirements.txt
    .env.example
    Dockerfile
  frontend/
    app/
      report/[runId]/
      history/
      globals.css
      layout.tsx
      page.tsx
    components/
    lib/
    types/
    package.json
    tailwind.config.ts
    .env.example
    Dockerfile
  infra/
    aws/
      terraform/
        main.tf
        variables.tf
        outputs.tf
  docker-compose.yml
  README.md
```

## Backend API

### `GET /health`
Returns service health.

### `POST /analyze`
Request:
```json
{
  "ticker": "NVDA",
  "days": 14
}
```
Response:
```json
{
  "run_id": "NVDA-<unique>",
  "status": "queued"
}
```

### `GET /report/{run_id}`
- `202` while queued/running
- `200` with full report JSON when completed
- `500` when failed

### `GET /history`
Returns metadata for previous runs.

### `GET /report/{run_id}/sources`
Returns citations and source metadata.

## Report Schema (Key Fields)

- `run_id`, `ticker`, `company_name`, `created_at`
- `executive_summary`, `business_overview`
- `fundamentals`, `filing_summary`, `news_summary`, `news_topics`
- `price_insights`
- `risks`, `catalysts`, `bull_case`, `bear_case`
- `recommendation`, `confidence`, `what_would_change_view`
- `section_citations`, `citations`, `raw_sources`
- `verifier_status`

## Local Setup

## 1) Backend

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # use copy on Windows
uvicorn app.main:app --reload --port 8000
```

Notes:
- Set `SEC_USER_AGENT` in `.env` to a valid identifier.
- If no LLM key is set, app runs deterministic local mode.

## 2) Frontend

```bash
cd frontend
npm install
cp .env.example .env.local   # use copy on Windows
npm run dev
```

Frontend runs at `http://localhost:3000` and calls backend at `http://localhost:8000`.

## Example API Calls

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"ticker":"NVDA","days":14}'

curl http://localhost:8000/report/<run_id>
curl http://localhost:8000/history
curl http://localhost:8000/report/<run_id>/sources
```

## Frontend Pages

- `/` Home: ticker + days input, generate report action
- `/report/[runId]`: polling status, memo dashboard, chart, citations panel
- `/history`: previous reports with reopen links

## Docker (Optional)

```bash
docker compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

## AWS-Friendly Deployment Plan

This repo includes `infra/aws/terraform` scaffolding for:
- S3 bucket (report payload archive)
- DynamoDB table (run metadata)
- ECR repositories (backend/frontend images)
- CloudWatch log group

Suggested production evolution:
1. Add VPC + ECS Fargate services for backend/frontend
2. Replace local JSON storage with S3 + DynamoDB storage adapter
3. Use SQS/EventBridge for async analysis jobs
4. Add IAM least-privilege, alarms, and dashboarding

## Screenshots (Placeholders)

- Home dashboard: `docs/screenshots/home.png`
- Report page: `docs/screenshots/report.png`
- History page: `docs/screenshots/history.png`

## Resume-Ready Highlights

- Built a modular **multi-agent GenAI system** with deterministic fallback behavior
- Implemented **RAG pipeline** with chunking, embeddings, FAISS retrieval, and source citations
- Designed a clean **FastAPI + Next.js** full-stack analytics product
- Added verifier layer for claim/citation consistency checks
- Structured codebase for **cloud migration (S3/DynamoDB/ECR/ECS)**
