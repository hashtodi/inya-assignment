# Integration Approach — Deliverable #5

## Overview

This document describes how the collections voice bot integrates with external systems
for borrower data retrieval, call outcome logging, and follow-up actions.

---

## Architecture Diagram

```mermaid
sequenceDiagram
    participant Inya as Inya Platform
    participant API as Backend API
    participant CRM as CRM System
    participant SMS as SMS Service

    Note over Inya: Outbound call triggered
    Inya->>API: POST /initial_message (mobile, conversation_id)
    API->>CRM: Query borrower by phone number
    CRM-->>API: Borrower data (name, EMI, due date, loan ID)
    API-->>Inya: Greeting text + user_context variables

    Note over Inya: Call in progress (voice bot conversation)

    Note over Inya: Call ends
    Inya->>Inya: Run Disposition Prompt on transcript
    Inya->>API: POST /call_outcome (STAGE_CODE, commitment, etc.)
    API->>CRM: Update borrower record with outcome
    API->>SMS: Send confirmation SMS (if PTP)
    API-->>Inya: 200 OK (logged)
```

---

## Integration Points

### 1. Pre-Call: Dynamic Messages API

**Purpose:** Fetch borrower-specific data before each call to personalize the greeting
and inject context variables into the system prompt.

| Detail | Value |
|--------|-------|
| **Trigger** | Automatically called by Inya before each outbound call |
| **Endpoint** | `POST /initial_message` |
| **Input** | `{ "conversation_id": "...", "mobile": "..." }` |
| **Output** | Greeting text + `user_context` with borrower variables |
| **Timeout** | 10 seconds (Inya enforced) |
| **Error handling** | Return HTTP 400 to cancel the call if borrower not found |

**Inya Configuration:**
- Manage Agent → Customize → Dynamic Messages: ON
- API URL: `https://<deployed-server>/initial_message`
- Method: POST

**What gets injected into the System Prompt:**
- `{{borrower_name}}` — Borrower's full name
- `{{emi_amount}}` — Overdue EMI amount in INR
- `{{due_date}}` — Original due date
- `{{days_past_due}}` — Number of days overdue
- `{{loan_id}}` — Unique loan identifier

---

### 2. Post-Call: Outcome Logging via Custom Integration

**Purpose:** After each call, send structured disposition data to our backend
for CRM updates, analytics, and follow-up scheduling.

| Detail | Value |
|--------|-------|
| **Trigger** | Inya post-call action (runs after call ends and disposition is extracted) |
| **Endpoint** | `POST /call_outcome` |
| **Input** | Disposition fields (STAGE_CODE, amounts, dates, notes) |
| **Output** | `{ "status": "logged" }` |

**Inya Configuration:**

1. **Create Custom Integration:**
   - Dashboard → Add Custom Integration
   - Name: `collections_backend`
   - Method: POST
   - URL: `https://<deployed-server>/call_outcome`

2. **Create Post-Call Action:**
   - Manage Agents → Select Agent → Action Tab → + Create Action
   - Name: `log_call_outcome`
   - Description: "Log the call outcome to the backend after every call ends."
   - Integration: `collections_backend`
   - Trigger: **Post-Call**
   - Variables to send:

| Variable | Description |
|----------|-------------|
| `STAGE_CODE` | Disposition code (PTP, CALLBACK, WRONG_NUMBER, etc.) |
| `PAYMENT_COMMITMENT_DATE` | Date borrower committed to pay (if any) |
| `PAYMENT_COMMITMENT_AMOUNT` | Amount borrower committed (if any) |
| `CALLBACK_DATE` | Requested callback date (if any) |
| `CALLBACK_TIME` | Requested callback time (if any) |
| `BORROWER_VERIFIED` | Whether borrower identity was confirmed |
| `OBJECTION_TYPE` | Type of objection raised |
| `NOTES` | Free-text summary |
| `borrower_name` | From pre-call context |
| `loan_id` | From pre-call context |

---

### 3. Optional: SMS Follow-Up

**Purpose:** Send a payment reminder SMS after a successful PTP outcome.

**Message Template:**
```
Hi {{borrower_name}}, as discussed, your EMI payment of Rs {{emi_amount}} is expected by
{{PAYMENT_COMMITMENT_DATE}}. Pay via UPI to emi@abcfinance or call 1800-XXX-XXXX for help.
— ABC Finance
```

**Implementation Options:**
- **Option A (Inya built-in):** Use Inya's Twilio SMS integration with a post-call action
  that triggers only when STAGE_CODE = PTP.
- **Option B (Backend):** The `/call_outcome` endpoint checks STAGE_CODE and triggers
  an SMS via Twilio/other SMS API from the backend.

---

## Backend API Summary

The backend is a lightweight FastAPI server (`backend/main.py`).

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check for monitoring |
| `/initial_message` | POST | Dynamic Messages API — serves borrower data to Inya |
| `/call_outcome` | POST | Receives and logs post-call disposition data |
| `/outcomes` | GET | Lists all logged outcomes (for demo/debug) |

**Current Implementation:** Mock borrower data in `borrower_data.py`. Outcomes stored as JSON files.

**Production Path:**
- Replace `borrower_data.py` with a database query (PostgreSQL, MySQL, etc.)
- Replace JSON file storage with CRM API calls (Zoho, Salesforce, etc.)
- Add authentication to API endpoints (API key or JWT)
- Deploy behind a reverse proxy with HTTPS

---

## Data Flow Summary

```
┌─────────────┐     Pre-Call      ┌──────────────┐     Query      ┌──────────┐
│   Inya.ai   │ ───────────────→  │  Backend API │ ─────────────→ │   CRM    │
│  Platform   │ ←───────────────  │  (FastAPI)   │ ←───────────── │ Database │
└─────────────┘  Greeting +       └──────────────┘  Borrower Data └──────────┘
       │          Context                │
       │                                 │
       │  Voice Call (Bot ↔ Borrower)    │
       │                                 │
       │         Post-Call               │
       │ ─────────────────────────────→  │
       │   Disposition Data              │
       │ ←─────────────────────────────  │
       │         200 OK                  │──→ CRM Update
                                         │──→ SMS (if PTP)
                                         │──→ Retry Schedule (if needed)
```

---

## Scalability Considerations

| Concern | Strategy |
|---------|----------|
| High call volume | Deploy backend with auto-scaling (Railway, AWS ECS, etc.) |
| API latency | Keep mock data in-memory. Use Redis cache for production DB queries. |
| Concurrent calls | FastAPI handles async requests natively. No blocking DB calls. |
| Data integrity | Use database transactions for CRM updates. Idempotent endpoints. |
| Monitoring | Health check endpoint + structured logging for observability. |
