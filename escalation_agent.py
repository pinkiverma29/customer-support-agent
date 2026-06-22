"""Human-in-the-loop escalation node.

Mirrors the course's HITL pattern: the agent pauses and emits a
long-running tool call that an external approval UI resolves by
calling back into the ADK Runner to resume this same invocation, e.g.
via `runner.run(..., resume=<tool_response>)` once a human agent has
reviewed the case.
"""

from google.adk.agents import LlmAgent
from google.adk.tools import LongRunningFunctionTool, ToolContext


def request_human_approval(reason: str, tool_context: ToolContext) -> dict:
    """Pause the graph and request a human agent's review.

    This is a long-running tool: ADK suspends the run after this
    returns and waits for an external system (the approval UI) to
    post a resolution back before the conversation continues.

    Args:
        reason: short, customer-facing-safe summary of why this needs
            a human (e.g. "refund of $149 exceeds $100 self-service
            limit").
    """
    tool_context.state["escalation_reason"] = reason
    tool_context.state["needs_escalation"] = False  # consumed by this node
    return {"status": "pending_human_review", "reason": reason}


escalation_agent = LlmAgent(
    name="escalation_agent",
    model="gemini-2.5-flash",
    instruction="""
You handle cases the graph could not resolve automatically: low
classification confidence, requests above policy limits, or an
explicit ask for a human.

Summarize the issue in one or two sentences using anything already in
session state (e.g. escalation_reason), call request_human_approval
with that summary, then tell the user a member of the support team
will follow up shortly. Never invent a resolution on a human's
behalf, and never promise a specific timeframe you don't know.
""",
    tools=[LongRunningFunctionTool(func=request_human_approval)],
)
