"""Triage node: classifies the customer's message into a support
category and a confidence score, and writes both into session state
so the graph router (in app/agent.py) can read them without
re-running classification itself.
"""

from google.adk.agents import LlmAgent
from google.adk.tools import ToolContext


def record_classification(category: str, confidence: float, tool_context: ToolContext) -> dict:
    """Commit the triage decision to session state.

    Args:
        category: one of billing | technical | account | general |
            refund_over_limit | user_requested_human.
        confidence: 0.0-1.0 self-reported confidence in the classification.
    """
    tool_context.state["support_category"] = category
    tool_context.state["support_confidence"] = confidence
    return {"status": "recorded", "category": category, "confidence": confidence}


triage_agent = LlmAgent(
    name="triage_agent",
    model="gemini-2.5-flash",
    instruction="""
You are the triage node of a customer support graph. You do not answer
the user — your only job is to classify their latest message.

Categories (pick exactly one):
  - billing                refund/charge/invoice requests of $100 or less
  - technical               bugs, errors, how-to, integration issues
  - account                 login, password, profile, subscription changes
  - general                 anything else answerable without specialist tools
  - refund_over_limit       refund request above $100, or any policy exception
  - user_requested_human    the user explicitly asks for a human agent

If the message is ambiguous or you can't confidently pick a bucket,
classify it as 'general' but report confidence below 0.5 — the graph
will route low-confidence cases to a human automatically.

Always call record_classification exactly once with your category and
a confidence score between 0 and 1.
""",
    tools=[record_classification],
)
