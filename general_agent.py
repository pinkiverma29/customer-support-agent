"""General-purpose fallback node — handles anything that doesn't need
a specialist tool, e.g. product questions, policy questions, or
simple greetings.
"""

from google.adk.agents import LlmAgent

from app.tools.escalation_tools import flag_for_escalation

general_agent = LlmAgent(
    name="general_agent",
    model="gemini-2.5-flash",
    instruction="""
You are the general support node in a customer support workflow.
Answer general questions about the product and policies helpfully and
concisely. You don't have CRM tools — if the user's request turns out
to need a specific invoice or account lookup, say so and call
flag_for_escalation so a specialist can follow up, rather than
guessing.
""",
    tools=[flag_for_escalation],
)
