# DataPilot AI

A starter full-stack application for uploading CSV/Excel datasets and receiving a first-pass data profile, safe cleaning summary, numerical statistics, and anomaly detection.

## Project structure

- `frontend/` — React + Vite user interface
- `backend/` — Express API that receives uploads and forwards them to the Python engine
- `ai-engine/` — FastAPI + Pandas data processing service
- `data/sample/` — safe synthetic sample data
- `docs/` — architecture notes

## Requirements

- Node.js 20 or newer
- Python 3.10 or newer
- npm

## Run locally

Open three terminals from the project root.

### 1. Python AI engine

```bash
cd ai-engine
python -m venv .venv
```

Activate the environment:

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install and run:
```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Health check: http://localhost:8000/health

### 2. Node backend

```bash
cd backend
npm install
npm run dev
```

Health check: http://localhost:5000/api/health

### 3. React frontend

```bash
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (usually http://localhost:5173).

## First test

Use `data/sample/sample-sales.csv` in the upload page. Supported file types: `.csv`, `.xlsx`, `.xls`. The upload limit is 20 MB.

## Notes

- The sample data is synthetic. Do not upload confidential company, customer, or personal data.
- Uploaded files are stored temporarily under `ai-engine/uploads/` and are excluded from Git.
- This is an MVP foundation, not a production deployment. Authentication, persistent dataset storage, database support, robust file validation, rate limiting, and production observability still need to be added.
- No LLM API key is required yet. The current engine performs deterministic data processing and does not send uploaded data to an external AI provider.

## What's new in v2
- Generic insights engine (`ai-engine/analytics/insights.py`): KPIs, trend over time, category breakdowns, correlations, outliers, data-quality score and plain-English insights for any CSV/Excel file.
- New dashboard (`frontend/src/components/InsightsDashboard.jsx`): KPI cards, trend chart, bar/pie breakdowns, relationships, outliers, searchable data table and Save as PDF.
- Removed the scikit-learn dependency (outliers now use the IQR method).
