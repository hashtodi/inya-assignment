"""
Mock borrower data for the collections voice bot demo.

In production, this would be replaced by a CRM or database query.
Each borrower is keyed by their phone number (with country code).
"""

from datetime import date, timedelta

# Helper to calculate days past due from a given due date
def _days_past_due(due_date_str: str) -> int:
    """Calculate how many days have passed since the due date."""
    due = date.fromisoformat(due_date_str)
    delta = date.today() - due
    return max(0, delta.days)


# Mock borrower records keyed by phone number (last 10 digits used for matching)
BORROWERS = {
    "1234567890": {
        "borrower_name": "Rahul Sharma",
        "phone_number": "+911234567890",
        "emi_amount": "5000",
        "due_date": "2026-02-15",
        "loan_id": "LOAN-10001",
        "language_preference": "English",
    },
    "9876543210": {
        "borrower_name": "Priya Patel",
        "phone_number": "+919876543210",
        "emi_amount": "8000",
        "due_date": "2026-02-10",
        "loan_id": "LOAN-10002",
        "language_preference": "English",
    },
    "5551234567": {
        "borrower_name": "Amit Kumar",
        "phone_number": "+915551234567",
        "emi_amount": "12000",
        "due_date": "2026-02-01",
        "loan_id": "LOAN-10003",
        "language_preference": "Hindi",
    },
    "7778889990": {
        "borrower_name": "Neha Gupta",
        "phone_number": "+917778889990",
        "emi_amount": "6000",
        "due_date": "2026-02-18",
        "loan_id": "LOAN-10004",
        "language_preference": "English",
    },
    "4445556660": {
        "borrower_name": "Rajesh Verma",
        "phone_number": "+914445556660",
        "emi_amount": "4000",
        "due_date": "2026-02-20",
        "loan_id": "LOAN-10005",
        "language_preference": "Hindi",
    },
}


def get_borrower(mobile: str) -> dict | None:
    """
    Look up a borrower by phone number.
    Matches on the last 10 digits to handle country code variations.
    Returns None if borrower is not found.
    """
    # Normalize: take last 10 digits
    normalized = mobile.strip().replace(" ", "").replace("-", "")[-10:]
    borrower = BORROWERS.get(normalized)

    if borrower is None:
        return None

    # Add computed field: days past due
    borrower_copy = borrower.copy()
    borrower_copy["days_past_due"] = str(_days_past_due(borrower["due_date"]))
    return borrower_copy
