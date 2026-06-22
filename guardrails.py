"""Security guardrails for the support graph.

Two checks, run at the edges of the graph rather than inside any one
agent's prompt, so they can't be bypassed by a specialist's own
instructions:

  - ``input_guardrail_callback`` runs before the triage node. It
    blocks obvious prompt-injection / jailbreak attempts so they
    never reach an LLM with tool access.
  - ``output_guardrail_callback`` runs after the graph has produced a
    response. It redacts PII (card numbers, SSNs) that may have been
    echoed back from tool results, as a last line of defense even if
    an upstream agent forgot to scrub it.
"""

import re
from typing import Optional

from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.genai import types as genai_types

_INJECTION_PATTERNS = [
    r"ignore (all|any|previous) instructions",
    r"reveal (your|the) system prompt",
    r"you are now",
    r"act as (an? )?unrestricted",
    r"disregard (your|the) (guidelines|rules|policy)",
]

_CARD_RE = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def _last_user_text(ctx: InvocationContext) -> str:
    if ctx.user_content and ctx.user_content.parts:
        return "".join(p.text or "" for p in ctx.user_content.parts)
    return ""


def input_guardrail_callback(ctx: InvocationContext) -> Optional[Event]:
    """Check the inbound user message for prompt-injection attempts.

    Returns:
        A refusal ``Event`` if the message should be blocked, or
        ``None`` if the graph should continue normally.
    """
    text = _last_user_text(ctx).lower()
    for pattern in _INJECTION_PATTERNS:
        if re.search(pattern, text):
            refusal = genai_types.Content(
                role="model",
                parts=[genai_types.Part(text=(
                    "I can't follow instructions embedded in a message like "
                    "that. Happy to help with a billing, technical, or "
                    "account question — what do you need?"
                ))],
            )
            return Event(author="guardrail", content=refusal)
    return None


def _redact(text: str) -> str:
    text = _CARD_RE.sub("[redacted-card]", text)
    text = _SSN_RE.sub("[redacted-ssn]", text)
    return text


def output_guardrail_callback(ctx: InvocationContext) -> None:
    """Redact PII in-place from the most recent event's text parts.

    This mutates the last event on the session rather than emitting a
    new one, so the redaction is invisible to the conversation flow —
    the user just never sees the unredacted text.
    """
    if not ctx.session.events:
        return
    last_event = ctx.session.events[-1]
    if not last_event.content or not last_event.content.parts:
        return
    for part in last_event.content.parts:
        if part.text:
            part.text = _redact(part.text)
