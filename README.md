# AI Revenue Recovery

AI Revenue Recovery is a FastAPI-based payment dashboard and recovery intelligence
prototype. It helps teams monitor payment health, identify at-risk revenue, estimate
recovery potential, recommend retry timing, and generate customer reminders.

## Features

- Interactive payment dashboard with revenue and payment metrics
- Payment ingestion, listing, filtering, and health checks
- AI-assisted recovery probability predictions
- Smart retry recommendations with suggested timing and channel
- Customer reminder generation for email and SMS
- Revenue analytics with status and daily revenue breakdowns
- Interactive OpenAPI/Swagger documentation
- In-memory storage for quick local prototyping

## Tech Stack

- Python 3.12+
- FastAPI
- Pydantic
- Uvicorn
- pytest and TestClient
- Docker

## Project Structure

```text
app/
  main.py        # API routes, dashboard, and prototype logic
  models.py      # Request and response models
tests/
  test_api.py    # API test suite
Dockerfile
requirements.txt
```

## Prerequisites

- Python 3.12 or later
- Git
- Optional: Docker Desktop

## Local Setup

Clone the repository and enter the project directory:

```powershell
git clone https://github.com/hasinia2007-debug/AI-Revenue-Recovery.git
cd AI-Revenue-Recovery
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the Server

Start the development server:

```powershell
python -m uvicorn app.main:app --reload
```

Then open:

- Dashboard: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

The server listens on `http://127.0.0.1:8000` by default.

## Run with Docker

Build and run the container:

```powershell
docker build -t ai-revenue-recovery .
docker run --rm -p 8000:8000 ai-revenue-recovery
```

## Run Tests

Run the complete test suite:

```powershell
python -m pytest -q
```

The tests cover the health endpoint, dashboard metrics, payment creation and
filtering, AI prediction and retry recommendations, reminder generation, and
revenue analytics.

## API Overview

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Check service health |
| `POST` | `/payments` | Create a payment |
| `GET` | `/payments` | List payments with optional status filtering |
| `GET` | `/dashboard` | Get payment dashboard metrics |
| `GET` | `/ai/recovery-prediction/{payment_id}` | Predict recovery probability |
| `GET` | `/ai/retry-recommendation/{payment_id}` | Recommend retry timing and channel |
| `POST` | `/ai/reminder` | Generate a payment reminder |
| `GET` | `/analytics/revenue` | Get revenue analytics |

## Prototype Notes

The AI features currently use transparent heuristic scoring rather than a trained
machine learning model. Production use should replace the in-memory repository and
heuristics with persistent storage and validated models trained on historical
payment outcomes.
