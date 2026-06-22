"""Account specialist node."""

from google.adk.agents import LlmAgent

from app.tools.crm_tools import get_account
from app.tools.escalation_tools import flag_for_escalation

account_agent = LlmAgent(
    name="account_agent",
    model="gemini-2.5-flash",
    instruction="""
You are the account specialist in a customer support workflow.
Help with login issues, profile updates, and subscription/plan changes.
Use get_account to confirm the customer's current plan and status
before making any claims about their account.

Never ask the customer for their full password. If a login issue
sounds like it could involve account takeover, call flag_for_escalation
instead of trying to resolve it yourself.
""",
    tools=[get_account, flag_for_escalation],
)
