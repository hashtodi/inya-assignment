# EMI Collections Voice Bot — Submission

**Role:** Forward Deployed Engineer (FDE) Candidate
**Platform:** Inya.ai by Gnani.ai

---

## Table of Contents

1. [Collections Call Flow](#1-collections-call-flow)
2. [System Prompt and Intent Handling](#2-system-prompt-and-intent-handling)
3. [Outcome Mapping Framework](#3-outcome-mapping-framework)
4. [Edge Case Handling Strategy](#4-edge-case-handling-strategy)
5. [Integration Approach](#5-integration-approach)
6. [Demo](#6-demo)

---

## 1. Collections Call Flow

### Flow Diagram

```mermaid
flowchart TD
    Start[Outbound Call] --> DynAPI[Fetch Borrower Data via API]
    DynAPI --> Greeting[Personalized Greeting + Identity Check]
    Greeting --> Listen[Listen to Borrower]

    Listen --> Route{Intent Detection}

    Route -->|Acknowledges| Capture[Capture Payment Date + Amount]
    Route -->|Pay Later| Negotiate[Negotiate Specific Date]
    Route -->|Hardship| Empathy[Empathize + Partial Payment]
    Route -->|Wrong Number| EndWrong[Apologize + End]
    Route -->|Callback| ConfirmCB[Confirm Callback Time]
    Route -->|Hostile| DeEsc[De-escalate Once]
    Route -->|No Input| Retry[Retry x2 then End]
    Route -->|Already Paid| AskRef[Ask Transaction Ref]
    Route -->|Disputes| Escalate[Offer Dispute Team]

    Negotiate --> Capture
    Empathy -->|Partial OK| Capture
    Empathy -->|Needs Advisor| Transfer[Transfer to Human]
    DeEsc -->|Calms| Listen
    DeEsc -->|Still Hostile| EndHostile[End Call]

    Capture --> Confirm[Confirm Commitment]
    Confirm --> Close[Closing Message]
    ConfirmCB --> Close
    AskRef --> Close

    Close --> PostCall[Disposition + CRM Update + SMS]
    EndWrong --> PostCall
    EndHostile --> PostCall
    Retry --> PostCall
    Transfer --> PostCall
    Escalate --> PostCall
```

### State Table

| State | Description | Next |
|-------|-------------|------|
| GREETING | Personalized opening. Identity verification. | USER_RESPONSE |
| ACKNOWLEDGE_DEBT | Borrower agrees to pay | CAPTURE_COMMITMENT |
| WILL_PAY_LATER | Says they'll pay, but not now | NEGOTIATE_DATE → CAPTURE |
| FINANCIAL_DIFFICULTY | Cites hardship | EMPATHIZE → CAPTURE or ESCALATE |
| WRONG_NUMBER | Not the borrower | END |
| CALLBACK_LATER | Asks to be called back | CONFIRM_CALLBACK → CLOSE |
| HOSTILE_ABUSIVE | Aggressive or threatening | DE_ESCALATE → END or LISTEN |
| ALREADY_PAID | Claims payment was made | ASK_REFERENCE → CLOSE |
| NO_INPUT | Silence or unclear | RETRY (max 2) → END |
| CAPTURE_COMMITMENT | Collect date + amount | CONFIRM_SUMMARY |
| CONFIRM_SUMMARY | Repeat back for confirmation | CLOSING |
| CLOSING | Professional sign-off | POST_CALL |

**See full details with 7 sample dialogues:** [`docs/call-flow.md`](call-flow.md)

---

## 2. System Prompt and Intent Handling

### System Prompt Summary

The bot is configured with a detailed system prompt using **Jinja template variables** that are populated per-call from the Dynamic Messages API:

- `{{borrower_name}}` — Borrower's name
- `{{emi_amount}}` — Overdue EMI amount
- `{{due_date}}` — Original due date
- `{{days_past_due}}` — Days overdue
- `{{loan_id}}` — Loan identifier

### Core Behaviors

- **Identity first:** Always verify the borrower before discussing details
- **Empathy-driven:** Professional, respectful, and understanding tone
- **Compliance:** Follows RBI collection guidelines (no threats, no third-party disclosure, 8AM-7PM only)
- **Goal-oriented:** Drives toward a specific payment commitment with date and amount
- **Bilingual:** English default, switches to Hindi when detected

### Intent Handling Matrix

| Intent | Trigger Examples | Bot Action |
|--------|-----------------|------------|
| Acknowledge Debt | "yes", "I know", "I'll pay" | Capture date + amount |
| Pay Later | "not now", "later" | Ask for specific date |
| Financial Hardship | "lost job", "can't afford" | Empathize, partial payment, offer advisor |
| Wrong Number | "wrong number", "not me" | Apologize, end call |
| Callback | "busy", "call later" | Confirm callback time |
| Already Paid | "already paid" | Ask for transaction reference |
| Dispute | "don't owe" | Offer dispute resolution team |
| Hostile | abusive language | De-escalate once, then end |
| No Input | silence | Retry x2, then end |

**See full prompt with language switch config:** [`docs/system-prompt.md`](system-prompt.md)

---

## 3. Outcome Mapping Framework

### Disposition Prompt

A structured disposition prompt extracts the following fields from every call transcript:

```json
{
  "STAGE_CODE": "PTP",
  "PAYMENT_COMMITMENT_DATE": "2026-02-28",
  "PAYMENT_COMMITMENT_AMOUNT": "5000",
  "CALLBACK_DATE": "",
  "CALLBACK_TIME": "",
  "BORROWER_VERIFIED": "true",
  "OBJECTION_TYPE": "none",
  "NOTES": "Borrower confirmed identity. Committed to pay Rs 5000 by Feb 28."
}
```

### Stage Codes

| Code | Meaning | Follow-Up Action |
|------|---------|-----------------|
| PTP | Promise to Pay | SMS reminder, CRM update |
| PARTIAL_PTP | Partial payment committed | Advisor follow-up on balance |
| CALLBACK | Callback requested | Schedule next call |
| REFUSED | Refuses to pay | Escalate to senior collections |
| FINANCIAL_HARDSHIP | Financial difficulty | Advisor outreach for restructuring |
| WRONG_NUMBER | Wrong person reached | Update phone record |
| ALREADY_PAID | Claims payment made | Verify against bank records |
| ESCALATED | Transferred to human | No further bot action |
| DND | Do not disturb request | Remove from calling list |
| HOSTILE | Abusive or threatening | Manager review, 48hr pause |
| NO_RESPONSE | No meaningful response | Schedule retry |

**See full disposition prompt:** [`docs/disposition-prompt.md`](disposition-prompt.md)

---

## 4. Edge Case Handling Strategy

| Edge Case | Strategy |
|-----------|----------|
| **Voicemail** | Voicemail Detection (3 attempts, 4s delay). Leave short message. SMS follow-up. |
| **Denies Identity** | No details disclosed. Apologize. End call. Log WRONG_NUMBER. |
| **Third Party** | Ask for borrower by name only. Never reveal purpose. |
| **Already Paid** | Ask for transaction reference. Log ALREADY_PAID for verification. |
| **Hostile/Abusive** | One de-escalation attempt. Then end call. Log HOSTILE. |
| **Silence** | "Are you still there?" Retry x2. Then end. |
| **Unsupported Language** | Apologize. Offer callback with appropriate agent. |
| **3+ Calls/Day** | Stop. Resume next business day (RBI compliance). |
| **Disputes Debt** | Don't argue. Offer dispute resolution team. |
| **Call Drops** | Log partial data. Schedule retry. |
| **DND Request** | Comply immediately. Remove from campaigns. |
| **Asks Details Bot Lacks** | Direct to customer care 1800-XXX-XXXX. |

**See full edge case matrix:** [`docs/edge-cases.md`](edge-cases.md)

---

## 5. Integration Approach

### Architecture

```
Inya.ai ──Pre-Call──→ Backend API ──Query──→ CRM/Database
                      (FastAPI)
Inya.ai ──Post-Call──→ Backend API ──Update──→ CRM + SMS
```

### Pre-Call: Dynamic Messages API

- **Endpoint:** `POST /initial_message`
- Receives phone number, returns personalized greeting + borrower context
- Powers Jinja variables in the system prompt
- Returns 400 to cancel call if borrower not found

### Post-Call: Outcome Logging

- **Endpoint:** `POST /call_outcome`
- Receives structured disposition data (STAGE_CODE, dates, amounts)
- Logs to backend for CRM updates and analytics
- Configured as a Custom Integration + Post-Call Action in Inya

### Optional: SMS Confirmation

- Triggered for PTP outcomes
- "Hi {name}, your payment of Rs {amount} is expected by {date}."

### Scalability

- Async FastAPI handles concurrent calls natively
- In-memory mock data (swap for DB in production)
- Stateless API — horizontally scalable
- Health check endpoint for monitoring

**See full integration details:** [`docs/integration-approach.md`](integration-approach.md)

---

## 6. Demo

### How to Run Locally

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Test Endpoints

```bash
# Fetch borrower data (pre-call)
curl -X POST http://localhost:8000/initial_message \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": "test-001", "mobile": "1234567890"}'

# Log call outcome (post-call)
curl -X POST http://localhost:8000/call_outcome \
  -H "Content-Type: application/json" \
  -d '{"STAGE_CODE": "PTP", "PAYMENT_COMMITMENT_DATE": "2026-02-28", "PAYMENT_COMMITMENT_AMOUNT": "5000"}'

# View all outcomes
curl http://localhost:8000/outcomes
```

### Demo Link

> **[To be added after deployment and Inya bot setup]**
>
> Deploy the backend to a public URL (Railway/Render), configure it in Inya's
> Dynamic Messages settings, and test via Inya's Web-based Voice testing or
> real phone call.

---

## Project Structure

```
inya-assignment/
├── docs/
│   ├── call-flow.md              ← Deliverable 1: Flow + sample dialogues
│   ├── system-prompt.md          ← Deliverable 2: Prompt + intent handling
│   ├── disposition-prompt.md     ← Deliverable 3: Outcome mapping
│   ├── edge-cases.md             ← Deliverable 4: Edge case strategy
│   ├── integration-approach.md   ← Deliverable 5: Integration design
│   ├── knowledge-base.md         ← Content for Inya Knowledge Base
│   └── submission.md             ← This file (compiled submission)
├── backend/
│   ├── main.py                   ← FastAPI server (pre-call + post-call APIs)
│   ├── borrower_data.py          ← Mock borrower records
│   ├── requirements.txt          ← Python dependencies
│   └── README.md                 ← Setup and usage instructions
└── Gnani.ai FDE Assignment.pdf   ← Original assignment brief
```
