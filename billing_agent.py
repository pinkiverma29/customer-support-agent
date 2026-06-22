"""Billing specialist node."""

from google.adk.agents import LlmAgent

from app.skills.skill_loader import load_skill
from app.tools.crm_tools import get_invoice, list_recent_charges
from app.tools.escalation_tools import flag_for_escalation
from app.tools.refund_tool import process_refund

_BASE_INSTRUCTION = """
You are the billing specialist in a customer support workflow.
Help with invoices, charges, and refunds at or below the policy limit.
Use get_invoice / list_recent_charges to look up real data before
answering — never guess at amounts, dates, or invoice IDs.

If a refund request is above the policy limit (see the skill below),
do not attempt process_refund. Call flag_for_escalation with a short
reason, then tell the user a specialist will review it shortly — the
graph will route the turn to a human right after you respond.
"""

billing_agent = LlmAgent(
    name="billing_agent",
    model="gemini-2.5-flash",
    instruction=_BASE_INSTRUCTION + "\n\n" + load_skill("refund_policy"),
    tools=[get_invoice, list_recent_charges, process_refund, flag_for_escalation],
)
