"""Shared tool used by specialist agents to hand a turn off to the
human-in-the-loop escalation node mid-flow (as opposed to triage-time
routing). The graph (app/agent.py) checks `needs_escalation` in
session state right after the specialist runs.
"""

from google.adk.tools import ToolContext


def flag_for_escalation(reason: str, tool_context: ToolContext) -> dict:
    """Mark the current turn as needing human review.

    Args:
        reason: short explanation of why this needs a human
            (e.g. "refund of $149 exceeds $100 self-service limit").

    Call this instead of attempting to resolve something yourself
    when it's outside policy — then tell the user a specialist will
    follow up, rather than pretending to complete the action.
    """
    tool_context.state["needs_escalation"] = True
    tool_context.state["escalation_reason"] = reason
    return {"status": "flagged", "reason": reason}
