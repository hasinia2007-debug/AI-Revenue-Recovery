# AI Revenue Recovery API

FastAPI backend for a payment recovery dashboard. It provides payment ingestion,
payment listing, health checks, and dashboard metrics.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation.

## Run tests

```powershell
pytest
```

## API endpoints

- `GET /health`
- `POST /payments`
- `GET /payments?status=failed&limit=50`
- `GET /dashboard`
- `GET /ai/recovery-prediction/{payment_id}`
- `GET /ai/retry-recommendation/{payment_id}`
- `POST /ai/reminder`
- `GET /analytics/revenue`

The AI endpoints use transparent heuristic scoring for this prototype. They
provide prediction, retry timing, and reminder recommendations without external
AI services; replace the scoring functions with a trained model when production
data is available.

The API currently uses in-memory storage for a runnable prototype. Replace the
repository storage in `app/main.py` with a database before production use.
