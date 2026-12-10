# Lablens

A calm, privacy-first medical lab report explainer built with **Next.js (TypeScript + Tailwind CSS + Framer Motion)**, **FastAPI (Python)**, **Groq**, **PostgreSQL / Supabase**, and **S3-compatible ephemeral storage**.

## Core Safety & Privacy Architecture

- **Deterministic Range Flagging:** High (`above`), low (`below`), and normal (`within`) flags are computed strictly in Python (`backend/app/services/flagging.py`) against the report's own reference ranges—never by an LLM.
- **Curated Knowledge Base:** Common biomarkers are backed by structured descriptions in `backend/app/data/knowledge_base.json` and the `curated_tests` Postgres table (`review_status` tracks clinician review).
- **Constrained Hybrid Groq Engine + Two-Stage Guardrail:** Groq (`llama-3.3-70b-versatile`) only generates calm summaries and doctor-visit questions from PII-stripped, curated context. Every output is checked by a deterministic regex filter + lightweight Groq safety classifier (`llama-3.1-8b-instant`) before display, falling back to a verified template if triggered.
- **Ephemeral by Default:** Session-only mode, 24-hour auto-purge lifecycle, zero third-party analytics on report pages, PII-redacted logs, and one-click **"Delete my data now"** hard-delete (`DELETE /api/reports/{report_id}`).

## Quick Local Run

### 1. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Add your GROQ_API_KEY in .env (optional: works in safe template mode without it)
uvicorn app.main:app --reload --port 8000
```

Run backend tests:
```powershell
pytest
```

### 2. Frontend (Next.js)

```powershell
cd frontend
copy .env.local.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000` and click **Try Interactive Demo Report** or upload a PDF/image.

### 3. Optional Local PostgreSQL + S3 (MinIO)

```powershell
docker compose up -d
```
Update `backend/.env` with `DATABASE_URL=postgresql+asyncpg://lablens:lablens_dev_password@localhost:5432/lablens` (or your Supabase Postgres connection string) and `STORAGE_BACKEND=s3`.
