"""Refund processing tool.

The $100 self-service cap is enforced HERE, in code — not just in the
agent's prompt instructions. This is a deliberate security pattern:
even if a user manages to social-engineer the LLM into attempting an
over-limit refund, the tool itself refuses to execute it. Prompt
instructions are necessary but not sufficient for policy enforcement.
"""

REFUND_POLICY_LIMIT = 100.00


def process_refund(invoice_id: str, amount: float) -> dict:
    """Process a refund for an invoice, up to the self-service policy
    limit.

    Args:
        invoice_id: the invoice being refunded, e.g. "INV-1001".
        amount: the refund amount in dollars.

    Returns:
        {"status": "processed", ...} if the refund went through, or
        {"status": "rejected", "reason": ...} if it exceeds policy —
        in which case the calling agent should escalate to a human
        instead of telling the user the refund failed outright.
    """
    if amount <= 0:
        return {"status": "rejected", "reason": "Refund amount must be positive."}

    if amount > REFUND_POLICY_LIMIT:
        return {
            "status": "rejected",
            "reason": (
                f"Amount ${amount:.2f} exceeds the self-service limit of "
                f"${REFUND_POLICY_LIMIT:.2f}; requires human approval."
            ),
        }

    return {"status": "processed", "invoice_id": invoice_id, "amount": amount}
