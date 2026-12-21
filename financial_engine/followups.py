"""Investigation procedures and corrective actions per risk indicator. Indicators are not evidence of fraud."""
RULES = [
    (("data_quality",), "Trace each figure to the source; re-add sub-totals.", "Correct extraction or posting errors, then re-run."),
    (("liquidity", "current ratio", "working capital"), "Age receivables and payables; review debts due within 12 months.", "Prepare a 13-week cash plan; speed up collection; renegotiate maturities."),
    (("debt", "leverage", "interest", "equity"), "Read loan agreements and covenants; reconcile balances to lender confirmations.", "Plan repayments or refinancing; consider adding equity."),
    (("cash",), "Reconcile cash to bank statements; compare profit with operating cash flow.", "Tighten collection, stock and payment controls."),
    (("expense", "cost", "margin", "loss", "profit"), "Break down costs by account and month; sample large invoices; check cut-off.", "Set budgets and approval limits; review prices and suppliers."),
    (("revenue", "sales", "receivable"), "Test revenue cut-off, credit notes and receipts after year end.", "Strengthen revenue recognition and credit controls."),
]


def follow_up(flag):
    text = f"{flag.severity} {flag.title}".lower()
    for words, procedure, action in RULES:
        if any(w in text for w in words):
            return procedure, action
    return "Obtain supporting documents and management's explanation.", "Decide once the cause is established."
