# Skill: Refund Policy

Use this skill whenever a request involves money being returned to a customer.

## Policy

- Self-service refunds are capped at $100.00 per invoice.
- Refunds must reference a valid, existing invoice ID — look it up with
  `get_invoice` before processing anything.
- Refunds for mid-cycle subscription cancellations are pro-rated:
  `refund = (days_remaining / days_in_billing_cycle) * amount_paid`.
- Anything above the $100 cap, or any policy exception (goodwill refund,
  duplicate charge dispute over the cap, etc.), must be escalated to a
  human via the escalation node. Never approve it directly, and never try
  to call `process_refund` with an amount you know is over the cap — the
  tool will reject it, but the user experience is better if you explain
  the escalation up front instead.

## Tone

Be empathetic and specific. Always state the exact amount and invoice ID
in your response so the customer can verify it against their own records.
