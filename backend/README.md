# Collections Bot Backend

A lightweight FastAPI server that powers the EMI Collections Voice Bot on Inya.ai.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/initial_message` | Dynamic Messages API — returns personalized greeting + borrower context |
| POST | `/call_outcome` | Post-call outcome logging — receives and stores disposition data |
| GET | `/outcomes` | List all logged call outcomes (for demo/debugging) |

## Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run Locally

```bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Test the API

```bash
# Health check
curl http://localhost:8000/health

# Pre-call: fetch borrower data
curl -X POST http://localhost:8000/initial_message \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "test-001", "mobile": "1234567890"}'

# Post-call: log an outcome
curl -X POST http://localhost:8000/call_outcome \
  -H "Content-Type: application/json" \
  -d '{"STAGE_CODE": "PTP", "PAYMENT_COMMITMENT_DATE": "2026-02-28", "PAYMENT_COMMITMENT_AMOUNT": "5000", "borrower_name": "Rahul Sharma", "loan_id": "LOAN-10001"}'

# View logged outcomes
curl http://localhost:8000/outcomes
```

## Deploy

Deploy to any platform that supports Python (Railway, Render, Fly.io, etc.).
Make sure port 8000 is exposed and the public URL is configured in Inya's Dynamic Messages settings.
