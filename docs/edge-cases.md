# Edge Case Handling Strategy — Deliverable #4

## Overview

This document covers all edge cases the collections voice bot may encounter,
along with the strategy for handling each one. These are implemented through
a combination of the system prompt, Inya platform settings, and backend logic.

---

## Edge Case Matrix

### 1. Voicemail Detected

| Aspect | Detail |
|--------|--------|
| **Detection** | Inya's built-in Voicemail Detection feature |
| **Configuration** | Manage Agent → Customize → Voicemail Detection |
| **Max Detection Attempts** | 3 |
| **Playback Delay** | 4 seconds (wait for greeting to finish) |
| **Voicemail Message** | "Hi, this is ABC Finance. We tried reaching you regarding an important payment update. Please call us back at 1800-XXX-XXXX. Thank you." |
| **Post-Detection Action** | Send SMS: "We tried calling you about your EMI payment. Call us at 1800-XXX-XXXX." |
| **Disposition** | NO_RESPONSE (voicemail sub-type logged in notes) |

---

### 2. Borrower Denies Identity

| Aspect | Detail |
|--------|--------|
| **Trigger** | Borrower says "that's not me", "wrong person", "no one by that name" |
| **Bot Behavior** | Apologize. Do NOT reveal any loan or payment details. End call. |
| **Sample Script** | "I apologize for the inconvenience. I'll update our records. Thank you for your time. Goodbye." |
| **Disposition** | WRONG_NUMBER |
| **Post-Call** | Update CRM record. Flag phone number for verification. |

---

### 3. Third Party Answers the Call

| Aspect | Detail |
|--------|--------|
| **Trigger** | Someone other than the borrower answers |
| **Bot Behavior** | Ask to speak with the borrower by name ONLY. Do not state the purpose. |
| **Sample Script** | "May I speak with [borrower_name], please?" |
| **If unavailable** | "No problem. We'll try again later. Thank you." End call. |
| **Compliance** | NEVER disclose loan details, company purpose, or EMI information to third party. |
| **Disposition** | CALLBACK (if borrower is available later) or NO_RESPONSE |

---

### 4. Borrower Claims Already Paid

| Aspect | Detail |
|--------|--------|
| **Trigger** | "I already paid", "payment is done", "check your records" |
| **Bot Behavior** | Acknowledge. Ask for transaction reference/date. Note for verification. |
| **Sample Script** | "Thank you for letting me know. Could you share the transaction reference number or the date you made the payment? I'll note it for our team to verify." |
| **Disposition** | ALREADY_PAID |
| **Post-Call** | Flag in CRM for ops team to verify payment against bank records. |

---

### 5. Borrower is Hostile or Abusive

| Aspect | Detail |
|--------|--------|
| **Trigger** | Abusive language, threats, raised voice, aggressive tone |
| **Bot Behavior** | Attempt ONE de-escalation. If hostility continues, end call politely. |
| **De-escalation Script** | "I understand you're frustrated, and I'm here to help find a solution that works for you. Would you like to discuss your options?" |
| **Termination Script** | "I respect your feelings. I'll note your feedback. If you'd like to reach us, our number is 1800-XXX-XXXX. Thank you. Goodbye." |
| **Disposition** | HOSTILE |
| **Post-Call** | Flag for manager review. Pause calling this borrower for 48 hours. |

---

### 6. No Response / Silence

| Aspect | Detail |
|--------|--------|
| **Trigger** | Silence for more than 5 seconds after a prompt |
| **Bot Behavior** | Retry up to 2 times with: "Are you still there? I'm calling about your EMI payment." |
| **After max retries** | "It seems like you might be busy. We'll try reaching you again. Goodbye." |
| **Disposition** | NO_RESPONSE |
| **Post-Call** | Schedule retry (respect 3 calls/day limit). |

---

### 7. Borrower Speaks Unsupported Language

| Aspect | Detail |
|--------|--------|
| **Trigger** | Borrower speaks in a language other than English or Hindi |
| **Bot Behavior** | Apologize and offer callback. |
| **Sample Script** | "I'm sorry, I can only assist in English or Hindi at the moment. We'll arrange for someone to call you back. Thank you." |
| **Disposition** | CALLBACK |
| **Post-Call** | Flag in CRM with language preference. Route to human agent with matching language. |

---

### 8. Multiple Failed Call Attempts

| Aspect | Detail |
|--------|--------|
| **Rule** | Maximum 3 contact attempts per borrower per day (RBI compliance) |
| **Implementation** | Backend tracks call count per borrower per day |
| **Behavior** | After 3 attempts in a day, stop calling. Resume next business day. |
| **After 7 consecutive failed days** | Escalate to senior collections team for manual intervention. |

---

### 9. Borrower Disputes the Debt

| Aspect | Detail |
|--------|--------|
| **Trigger** | "I don't owe anything", "this is wrong", "I never took a loan" |
| **Bot Behavior** | Do NOT argue. Offer escalation to dispute resolution team. |
| **Sample Script** | "I understand your concern. I'd like to connect you with our dispute resolution team who can look into this for you. Would that be okay?" |
| **If agrees** | Transfer to human agent / escalate. |
| **If refuses** | "I've noted your concern. You can also reach our grievance team at grievances@abcfinance.com. Thank you for your time." |
| **Disposition** | ESCALATED (if transferred) or REFUSED (if borrower refuses help) |

---

### 10. Call Drops Mid-Conversation

| Aspect | Detail |
|--------|--------|
| **Trigger** | Network issue, borrower hangs up, technical failure |
| **Bot Behavior** | Call ends automatically |
| **Disposition** | Based on what was captured before the drop |
| **Post-Call** | If no commitment was captured, schedule a retry call |

---

### 11. Borrower Requests DND (Do Not Disturb)

| Aspect | Detail |
|--------|--------|
| **Trigger** | "Don't call me again", "stop calling", "remove my number" |
| **Bot Behavior** | Acknowledge and comply immediately. |
| **Sample Script** | "I understand. I'll ensure you're removed from our calling list. If you need to reach us, our number is 1800-XXX-XXXX. Thank you." |
| **Disposition** | DND |
| **Post-Call** | Mark as DND in CRM. Remove from all automated calling campaigns. |

---

### 12. Borrower Asks for Loan Details Not Available to Bot

| Aspect | Detail |
|--------|--------|
| **Trigger** | "What's my total outstanding?", "What's the interest rate?", "When does my loan end?" |
| **Bot Behavior** | Explain limitations. Offer to connect with customer care. |
| **Sample Script** | "I don't have those details right now. For detailed loan information, you can contact our customer care at 1800-XXX-XXXX or visit abcfinance.com. Can I help with anything else regarding your EMI payment?" |
| **Disposition** | Based on the call's final outcome (PTP, CALLBACK, etc.) |

---

## Inya Platform Configuration for Edge Cases

| Feature | Setting | Path in Inya |
|---------|---------|-------------|
| Voicemail Detection | Max attempts: 3, Delay: 4s | Manage Agent → Customize → Voicemail Detection |
| Language Switch | English + Hindi | Manage Agent → Overview → Language Switch Prompt |
| ASR Sensitivity | Default (adjust if too many NO_INPUT) | Manage Agent → Customize → Advanced ASR |
| Call Transfer | Enable for escalation scenarios | Agent Chain → Event Node → Transfer |
