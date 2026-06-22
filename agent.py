"""
Graph Workflow root agent for the Customer Support Agent.

Built on Google ADK 2.0. Implements a small, explicit graph workflow on
top of ADK's BaseAgent extension point: a directed graph of specialist
nodes with conditional routing decided by the Triage node's
classification, plus a conditional edge to a human-in-the-loop
escalation node.

    triage --(category, confidence)--> {billing|technical|account|general}
                                              |
                                  needs_escalation? --(yes)--> escalation
"""

from typing import AsyncGenerator

from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event

from app.security.guardrails import input_guardrail_callback, output_guardrail_callback
from app.sub_agents.account_agent import account_agent
from app.sub_agents.billing_agent import billing_agent
from app.sub_agents.escalation_agent import escalation_agent
from app.sub_agents.general_agent import general_agent
from app.sub_agents.technical_agent import technical_agent
from app.sub_agents.triage_agent import triage_agent

# Graph edges: maps the triage node's classification output to the
# specialist node that should handle the turn next.
ROUTING_TABLE = {
    "billing": billing_agent,
    "technical": technical_agent,
    "account": account_agent,
    "general": general_agent,
}

# Categories that always route straight to a human, regardless of
# confidence score.
DIRECT_ESCALATION_CATEGORIES = {"refund_over_limit", "user_requested_human"}

CONFIDENCE_THRESHOLD = 0.55


class GraphWorkflowAgent(BaseAgent):
    """Customer support graph: one router node (triage) and four
    worker nodes, with a conditional edge to a human-in-the-loop
    escalation node — both before and after the worker node runs.
    """

    name: str = "customer_support_graph"

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        # 1. Security: validate / sanitize the inbound user turn
        #    before it ever reaches an LLM node.
        blocked_event = input_guardrail_callback(ctx)
        if blocked_event:
            yield blocked_event
            return

        # 2. Triage node — classifies the request and writes the
        #    result into session state for the router below.
        async for event in triage_agent.run_async(ctx):
            yield event

        category: str = ctx.session.state.get("support_category", "general")
        confidence: float = ctx.session.state.get("support_confidence", 0.0)

        # 3. Conditional edge (pre-specialist): low-confidence or
        #    explicitly sensitive categories skip the specialist
        #    entirely and go straight to the human-in-the-loop node.
        if confidence < CONFIDENCE_THRESHOLD or category in DIRECT_ESCALATION_CATEGORIES:
            async for event in escalation_agent.run_async(ctx):
                yield event
            output_guardrail_callback(ctx)
            return

        # 4. Specialist node — resolves the request using its own tools.
        specialist = ROUTING_TABLE.get(category, general_agent)
        async for event in specialist.run_async(ctx):
            yield event

        # 5. Conditional edge (post-specialist): a specialist can
        #    still request escalation mid-flow (e.g. refund amount
        #    exceeds policy), discovered only after it ran its tools.
        if ctx.session.state.get("needs_escalation"):
            async for event in escalation_agent.run_async(ctx):
                yield event

        # 6. Security: redact PII / scrub policy-violating content
        #    from the final response before it leaves the graph.
        output_guardrail_callback(ctx)


root_agent = GraphWorkflowAgent()
