# Collections Call Flow — Deliverable #1

## Overview

This document defines the end-to-end conversational flow for the EMI Collections Voice Bot.
The bot handles outbound calls to borrowers who are 1–30 days past due on their EMI payments.

---

## Flow Diagram (Mermaid)

```mermaid
flowchart TD
    Start[Outbound Call Triggered] --> DynAPI[Dynamic Messages API fetches borrower data]
    DynAPI --> Greeting[Personalized Greeting + Identity Verification]
    Greeting --> UserResp[Listen to Borrower Response]

    UserResp --> Intent{Intent Detection}

    Intent -->|Confirms identity & acknowledges debt| AckDebt[Acknowledge Debt Path]
    Intent -->|"Will pay later"| PayLater[Will Pay Later Path]
    Intent -->|"Financial difficulty"| Hardship[Financial Hardship Path]
    Intent -->|"Wrong number"| WrongNum[Wrong Number Path]
    Intent -->|"Call me back later"| Callback[Callback Path]
    Intent -->|Hostile / abusive| Hostile[Hostile Path]
    Intent -->|"Already paid"| AlreadyPaid[Already Paid Path]
    Intent -->|Disputes debt| Dispute[Dispute Path]
    Intent -->|No input / silence| NoInput[No Input Path]

    AckDebt --> Capture[Capture Payment Date + Amount]
    PayLater --> Negotiate[Negotiate Specific Date]
    Negotiate --> Capture

    Hardship --> Empathize[Empathize + Explore Partial Payment]
    Empathize --> CanResolve{Can resolve?}
    CanResolve -->|Yes, partial payment| Capture
    CanResolve -->|No, needs advisor| Escalate[Transfer to Human Agent]

    WrongNum --> EndWrong[Apologize + End Call]
    Callback --> ConfirmCB[Confirm Callback Date & Time]
    Hostile --> DeEscalate[Attempt De-escalation]
    DeEscalate -->|Calms down| UserResp
    DeEscalate -->|Still hostile| EndHostile[End Call + Escalate]

    AlreadyPaid --> AskRef[Ask for Transaction Reference]
    AskRef --> LogPaid[Log ALREADY_PAID for Verification]

    Dispute --> OfferEscalate[Offer Escalation to Dispute Team]
    OfferEscalate --> Escalate

    NoInput --> Retry{Retry count < 2?}
    Retry -->|Yes| RepeatPrompt[Repeat: Are you still there?]
    RepeatPrompt --> UserResp
    Retry -->|No| EndSilent[End Call + Log NO_RESPONSE]

    Capture --> Confirm[Confirm Commitment Back to Borrower]
    Confirm --> Closing[Professional Closing Message]
    ConfirmCB --> Closing

    Closing --> PostCall[Post-Call Actions]
    PostCall --> Dispo[Disposition: Extract STAGE_CODE + fields]
    PostCall --> CRM[CRM / Backend Update]
    PostCall --> SMS[Optional: SMS Confirmation]

    EndWrong --> PostCall
    EndHostile --> PostCall
    EndSilent --> PostCall
    LogPaid --> Closing
```

---

## Call Flow States

| State | Description | Next States |
|---|---|---|
| GREETING | Bot greets borrower by name, mentions EMI amount and due date. Asks to confirm identity. | USER_RESPONSE |
| USER_RESPONSE | Bot listens to borrower's reply. | INTENT_ROUTING |
| ACKNOWLEDGE_DEBT | Borrower confirms identity and acknowledges the overdue EMI. | CAPTURE_COMMITMENT |
| WILL_PAY_LATER | Borrower says they will pay but not right now. | NEGOTIATE_DATE |
| NEGOTIATE_DATE | Bot asks for a specific date. Mentions late fee consequences. | CAPTURE_COMMITMENT |
| FINANCIAL_DIFFICULTY | Borrower says they are facing financial hardship. | EMPATHIZE_OPTIONS |
| EMPATHIZE_OPTIONS | Bot shows empathy. Asks if partial payment is possible. Offers senior advisor. | CAPTURE_COMMITMENT or ESCALATE |
| WRONG_NUMBER | Borrower says this is not them or wrong number. | LOG_AND_END |
| CALLBACK_LATER | Borrower asks to be called back at another time. | CONFIRM_CALLBACK |
| CONFIRM_CALLBACK | Bot confirms a specific callback date and time. | CLOSING |
| HOSTILE_ABUSIVE | Borrower is aggressive, uses abusive language, or threatens. | DE_ESCALATE or ESCALATE |
| DE_ESCALATE | Bot attempts one calm de-escalation. | USER_RESPONSE or ESCALATE |
| ALREADY_PAID | Borrower claims they already made the payment. | ASK_REFERENCE → LOG_AND_CLOSE |
| DISPUTE_DEBT | Borrower disputes they owe anything. | OFFER_ESCALATION → ESCALATE |
| NO_INPUT | Silence or unintelligible input. | RETRY (max 2) or LOG_AND_END |
| CAPTURE_COMMITMENT | Bot asks for specific payment date and amount. | CONFIRM_SUMMARY |
| CONFIRM_SUMMARY | Bot repeats commitment back: "So you will pay Rs X by Date Y, correct?" | CLOSING |
| CLOSING | Professional sign-off. Thanks borrower. | POST_CALL_ACTIONS |
| POST_CALL_ACTIONS | Disposition extraction, CRM update, optional SMS. | END |

---

## Sample Dialogues

### Scenario 1: Successful Promise to Pay (PTP)

```
BOT:  Hello Rahul, this is calling from ABC Finance. I'm reaching out regarding 
      your EMI payment of Rs 5,000 that was due on February 15th. Am I speaking 
      with Rahul Sharma?

USER: Yes, this is Rahul.

BOT:  Thank you for confirming, Rahul. Your EMI of Rs 5,000 is currently 9 days 
      overdue. To avoid any additional late fees, could you let me know when you 
      plan to make this payment?

USER: I can pay by this Friday.

BOT:  That's great, Rahul. Just to confirm — you will make a payment of Rs 5,000 
      by Friday, February 28th. Is that correct?

USER: Yes, that's correct.

BOT:  Wonderful. I've noted your commitment. You can pay via UPI, NEFT, or 
      auto-debit. Is there anything else I can help you with?

USER: No, that's all.

BOT:  Thank you for your time, Rahul. Have a good day. Goodbye.
```

**Disposition:** STAGE_CODE = PTP, PAYMENT_COMMITMENT_DATE = 2026-02-28, PAYMENT_COMMITMENT_AMOUNT = 5000

---

### Scenario 2: Will Pay Later / Negotiation

```
BOT:  Hello Priya, this is calling from ABC Finance regarding your EMI of Rs 8,000 
      due on February 10th. Am I speaking with Priya Patel?

USER: Yes. I know about it, but I can't pay right now.

BOT:  I understand, Priya. Could you share when you expect to be able to make the 
      payment? Paying sooner helps you avoid additional late fees that accumulate 
      after 15 days.

USER: Maybe by the 5th of next month.

BOT:  Thank you. So you plan to pay Rs 8,000 by March 5th. Is that correct?

USER: Yes.

BOT:  I've noted that. We'll follow up if needed. Thank you, Priya. Have a good day.
```

**Disposition:** STAGE_CODE = PTP, PAYMENT_COMMITMENT_DATE = 2026-03-05, PAYMENT_COMMITMENT_AMOUNT = 8000

---

### Scenario 3: Financial Difficulty

```
BOT:  Hello Amit, this is calling from ABC Finance regarding your EMI of Rs 12,000 
      due on February 1st. Am I speaking with Amit Kumar?

USER: Yes. Look, I lost my job last month. I really can't pay right now.

BOT:  I'm sorry to hear about your situation, Amit. I completely understand that 
      unexpected circumstances can make things difficult. Would you be able to 
      make a partial payment for now? Even a smaller amount would help.

USER: I could maybe manage 3,000 this month.

BOT:  That would be helpful. So you can pay Rs 3,000 — by when would that be?

USER: By the end of this month.

BOT:  Thank you, Amit. I've noted a partial payment of Rs 3,000 by February 28th. 
      Would you also like me to connect you with a senior advisor who can discuss 
      a revised payment plan?

USER: Yes, that would be helpful.

BOT:  I'll arrange that. Someone will reach out to you. Thank you for your time, 
      Amit. Take care.
```

**Disposition:** STAGE_CODE = PARTIAL_PTP, PAYMENT_COMMITMENT_DATE = 2026-02-28, PAYMENT_COMMITMENT_AMOUNT = 3000, OBJECTION_TYPE = financial_difficulty

---

### Scenario 4: Wrong Number

```
BOT:  Hello, this is calling from ABC Finance. Am I speaking with Suresh Reddy?

USER: No, you have the wrong number. There's no Suresh here.

BOT:  I apologize for the inconvenience. I'll update our records. Thank you 
      for your time. Goodbye.
```

**Disposition:** STAGE_CODE = WRONG_NUMBER

---

### Scenario 5: Callback Request

```
BOT:  Hello Neha, this is calling from ABC Finance regarding your EMI of Rs 6,000 
      due on February 18th. Am I speaking with Neha Gupta?

USER: Yes, but I'm in a meeting right now. Can you call me back later?

BOT:  Of course, Neha. What time would be convenient for a callback?

USER: After 4 PM today.

BOT:  Noted. We'll call you back after 4 PM today. Thank you, Neha. Goodbye.
```

**Disposition:** STAGE_CODE = CALLBACK, CALLBACK_DATE = 2026-02-24, CALLBACK_TIME = 16:00

---

### Scenario 6: Hostile / Abusive Borrower

```
BOT:  Hello Vikram, this is calling from ABC Finance regarding your EMI of Rs 10,000 
      due on February 5th. Am I speaking with Vikram Singh?

USER: Stop calling me! I told you people already, I'm not paying!

BOT:  I understand your frustration, Vikram. I'm here to help find a solution 
      that works for you. Would you like to discuss any options?

USER: No! Don't call me again! [uses abusive language]

BOT:  I understand. I'll note your request. If you change your mind, you can reach 
      us at 1800-XXX-XXXX. Thank you. Goodbye.
```

**Disposition:** STAGE_CODE = HOSTILE, OBJECTION_TYPE = hostile

---

### Scenario 7: Hindi Language Switch

```
BOT:  Hello Rajesh, this is calling from ABC Finance regarding your EMI of 
      Rs 4,000 due on February 20th. Am I speaking with Rajesh Verma?

USER: Haan, main Rajesh bol raha hoon. Hindi mein baat karo.

BOT:  Bilkul, Rajesh ji. Aapka Rs 4,000 ka EMI February 20 ko due tha. 
      Kya aap bata sakte hain ki aap ye payment kab tak kar payenge?

USER: Main next week tak kar dunga.

BOT:  Dhanyavaad, Rajesh ji. Toh aap Rs 4,000 agle hafte tak, yani 3 March 
      tak, pay karenge. Kya ye sahi hai?

USER: Haan, sahi hai.

BOT:  Bahut accha. Maine ye note kar liya hai. Dhanyavaad, Rajesh ji. 
      Aapka din shubh ho. Namaste.
```

**Disposition:** STAGE_CODE = PTP, PAYMENT_COMMITMENT_DATE = 2026-03-03, PAYMENT_COMMITMENT_AMOUNT = 4000

---

## Transition Rules Summary

1. **Identity verification is mandatory** before disclosing any loan details.
2. **Maximum 2 retries** for no-input/unclear responses, then end call gracefully.
3. **One de-escalation attempt** for hostile borrowers, then end call.
4. **Always capture a specific date** when borrower agrees to pay or callback.
5. **Always confirm commitment** by repeating it back to borrower.
6. **Escalate to human** for: financial hardship needing restructuring, disputes, persistent hostility.
7. **Language switch** happens seamlessly mid-conversation when Hindi is detected.
