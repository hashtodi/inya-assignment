"""
Collections Voice Bot — Backend API

This FastAPI server provides two endpoints for the Inya.ai voice bot:
1. POST /initial_message  — Dynamic Messages API (called before each call)
2. POST /call_outcome     — Post-call outcome logging (called after each call)

Run with: uvicorn main:app --host 0.0.0.0 --port 8000
"""

import json
import logging
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from borrower_data import get_borrower

# ──────────────────────────────────────────────
# App Setup
# ──────────────────────────────────────────────

app = FastAPI(
    title="Collections Bot Backend",
    description="Backend API for the EMI Collections Voice Bot on Inya.ai",
    version="1.0.0",
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Directory to store call outcome logs (simple JSON file for demo)
OUTCOMES_DIR = Path("call_outcomes")
OUTCOMES_DIR.mkdir(exist_ok=True)


# ──────────────────────────────────────────────
# Health Check
# ──────────────────────────────────────────────

@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "collections-bot-backend"}


# ──────────────────────────────────────────────
# Dynamic Messages API (Pre-Call)
# ──────────────────────────────────────────────

@app.post("/initial_message")
async def bot_initial_message(request: Request):
    """
    Called by Inya before each outbound call.

    Receives: { "conversation_id": "...", "mobile": "..." }
    Returns: personalized greeting + borrower context variables.

    If borrower is not found, returns 400 to prevent the call.
    """
    body = await request.json()
    mobile = body.get("mobile", "")
    conversation_id = body.get("conversation_id", "unknown")

    logger.info(f"Pre-call request for mobile={mobile}, conversation_id={conversation_id}")

    # Look up borrower data
    borrower = get_borrower(mobile)

    if borrower is None:
        # Return 400 so Inya does NOT trigger the call
        logger.warning(f"Borrower not found for mobile={mobile}")
        return JSONResponse(
            content={"error": "Borrower not found"},
            status_code=400,
        )

    # Build personalized greeting
    greeting = (
        f"Hello {borrower['borrower_name']}, this is calling from ABC Finance "
        f"regarding your EMI payment of Rs {borrower['emi_amount']} that was due "
        f"on {borrower['due_date']}. Am I speaking with {borrower['borrower_name']}?"
    )

    # Build Inya-compatible response
    response_data = {
        "additional_info": {
            "inya_data": {
                "text": greeting,
                "user_context": {
                    "borrower_name": borrower["borrower_name"],
                    "phone_number": borrower["phone_number"],
                    "emi_amount": borrower["emi_amount"],
                    "due_date": borrower["due_date"],
                    "days_past_due": borrower["days_past_due"],
                    "loan_id": borrower["loan_id"],
                    "language_preference": borrower["language_preference"],
                },
            }
        }
    }

    logger.info(f"Returning greeting for {borrower['borrower_name']}")
    return JSONResponse(content=response_data, status_code=200)


# ──────────────────────────────────────────────
# Call Outcome Logging (Post-Call)
# ──────────────────────────────────────────────

@app.post("/call_outcome")
async def log_call_outcome(request: Request):
    """
    Called by Inya's post-call action to log structured call outcomes.

    Receives disposition data (STAGE_CODE, commitment details, etc.)
    and persists it to a JSON file for the demo.
    """
    body = await request.json()
    logger.info(f"Call outcome received: {json.dumps(body, indent=2)}")

    # Add a timestamp to the outcome
    outcome = {
        "timestamp": datetime.now().isoformat(),
        "data": body,
    }

    # Save to a JSON file named by timestamp
    filename = f"outcome_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = OUTCOMES_DIR / filename

    with open(filepath, "w") as f:
        json.dump(outcome, f, indent=2)

    logger.info(f"Outcome saved to {filepath}")

    return JSONResponse(
        content={"status": "logged", "file": filename},
        status_code=200,
    )


# ──────────────────────────────────────────────
# List Logged Outcomes (for demo/debugging)
# ──────────────────────────────────────────────

@app.get("/outcomes")
async def list_outcomes():
    """List all logged call outcomes. Useful for demo and debugging."""
    outcomes = []
    for filepath in sorted(OUTCOMES_DIR.glob("*.json")):
        with open(filepath) as f:
            outcomes.append(json.load(f))
    return {"count": len(outcomes), "outcomes": outcomes}
