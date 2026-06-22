"""Mock CRM data access tools.

In production these would call a real CRM / billing system. For the
capstone demo they read from an in-memory mock dataset so the whole
agent graph is runnable without external credentials or network
access. Each function is a plain Python function so it can be used
two ways:

  1. Passed directly to an ADK ``LlmAgent`` as a ``FunctionTool``.
  2. Registered on the MCP server in ``mcp_server/server.py`` and
     called over the MCP protocol instead.
"""

_MOCK_INVOICES = {
    "INV-1001": {"customer_id": "CUST-42", "amount": 49.99, "status": "paid", "date": "2026-06-01"},
    "INV-1002": {"customer_id": "CUST-42", "amount": 149.00, "status": "paid", "date": "2026-06-10"},
    "INV-1003": {"customer_id": "CUST-77", "amount": 19.00, "status": "refunded", "date": "2026-05-22"},
}

_MOCK_ACCOUNTS = {
    "CUST-42": {"email": "demo.user@example.com", "plan": "Pro", "status": "active"},
    "CUST-77": {"email": "second.user@example.com", "plan": "Basic", "status": "active"},
}


def get_invoice(invoice_id: str) -> dict:
    """Look up a single invoice by ID.

    Args:
        invoice_id: e.g. "INV-1001".

    Returns:
        The invoice record, or {"found": False} if it doesn't exist.
    """
    invoice = _MOCK_INVOICES.get(invoice_id)
    if not invoice:
        return {"found": False}
    return {"found": True, "invoice_id": invoice_id, **invoice}


def list_recent_charges(customer_id: str) -> dict:
    """List recent charges for a customer.

    Args:
        customer_id: e.g. "CUST-42".

    Returns:
        A list of invoices belonging to that customer.
    """
    charges = [
        {"invoice_id": inv_id, **data}
        for inv_id, data in _MOCK_INVOICES.items()
        if data["customer_id"] == customer_id
    ]
    return {"customer_id": customer_id, "charges": charges}


def get_account(customer_id: str) -> dict:
    """Look up account/profile details for a customer.

    Args:
        customer_id: e.g. "CUST-42".

    Returns:
        The account record, or {"found": False} if it doesn't exist.
    """
    account = _MOCK_ACCOUNTS.get(customer_id)
    if not account:
        return {"found": False}
    return {"found": True, "customer_id": customer_id, **account}
