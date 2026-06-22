# Customer Support Graph Agent
### A graph-workflow support agent that knows when to escalate to a human

**Track:** Agents for Business

---

## The Problem

Most customer-support chatbots fall into one of two failure modes. Either they
over-automate — quietly approving a $200 refund because the LLM was talked into it — or
they under-automate, routing every single message to a human queue and defeating the
point of having an agent at all. Support teams need automation for the high-volume,
low-risk stuff (checking an invoice, walking through a known bug) and a reliable, fast
hand-off for anything sensitive (large refunds, account security, an upset customer
asking for a human). The hand-off decision can't live only in a prompt — it has to be
enforced in code, or it's only a suggestion.

## The Solution

This project is a small, explicit **graph workflow** built on Google ADK 2.0: one triage
node classifies every incoming message and writes a category + confidence score to
session state; a router then sends the turn down one of two paths — a specialist node
with real tools, or a human-in-the-loop escalation node. Critically, the escalation path
isn't only decided up front. A specialist can discover mid-turn that a request is outside
policy (e.g. a refund above the $100 self-service cap) and flag the turn for escalation
itself, which the graph checks for *after* the specialist runs. That's a second,
post-hoc conditional edge — the graph isn't a single fork, it's a loop-back point.

## Architecture

```
                         ┌───────────────┐
            user msg --> │  Triage Node  │  (classifies + confidence score)
                         └───────┬───────┘
                                 │
              confidence < 0.55  │  confidence >= 0.55
              or sensitive cat.  │
                    ┌────────────┴────────────┐
                    ▼                          ▼
          ┌───────────────────┐     ┌─────────────────────┐
          │  Escalation Node   │     │   Specialist Node    │
          │  (HITL, long-      │◄────┤  billing | technical │
          │  running approval) │ may │  account | general   │
          └───────────────────┘ esc. └─────────────────────┘
                    │                          │
                    └────────────┬─────────────┘
                                  ▼
                       output guardrail (PII redaction)
                                  ▼
                              response
```

**Triage node** — an `LlmAgent` whose only job is classification. It calls a
`record_classification` tool to write `support_category` and `support_confidence`
into session state, rather than answering the user directly. Keeping triage
single-purpose makes its behavior easy to reason about and test independently of the
specialists.

**Specialist nodes** — four `LlmAgent`s (billing, technical, account, general), each
with its own narrow tool set pulled from a mock CRM (`get_invoice`,
`list_recent_charges`, `get_account`) plus `process_refund`. None of them can see or
call another specialist's tools, which keeps the blast radius of a bad classification
small.

**Escalation node** — uses ADK's `LongRunningFunctionTool` to model the
human-in-the-loop pause: the agent calls `request_human_approval`, the run suspends,
and an external approval UI would resume it once a human reviews the case. This mirrors
the HITL `/run` resume pattern covered in the course's ambient-agent material.

**The router itself** — rather than guessing at an undocumented "graph builder" API, I
built `GraphWorkflowAgent` as a custom subclass of ADK's `BaseAgent`, implementing
`_run_async_impl` directly. This is the documented extension point for custom control
flow in ADK, and it makes the graph's edges plain, ordinary Python — readable as a
state machine, not hidden inside a config object.

## Security

Two guardrails sit at the edges of the graph, not inside any one specialist's prompt,
so they can't be bypassed by a specialist's own instructions:

- **Input guardrail** — regex-matches the inbound message against common
  prompt-injection phrasing ("ignore all previous instructions", "reveal your system
  prompt", etc.) before triage even runs, and returns a polite refusal instead of
  forwarding the message to any LLM with tool access.
- **Output guardrail** — redacts credit-card-shaped and SSN-shaped strings from the
  final response, as a last line of defense in case a tool result echoed something it
  shouldn't have.
- **Defense in depth on the refund cap** — the $100 self-service limit is enforced
  *inside* `process_refund` itself, not only in the billing agent's prompt. Even if a
  user successfully social-engineers the LLM into attempting an over-limit refund, the
  tool refuses to execute it. This is covered by unit tests in `tests/`.

## Agent Skills

The billing agent's refund policy lives in `app/skills/refund_policy/SKILL.md`, a plain
markdown file loaded into the agent's instruction at construction time rather than
hard-coded into a Python string. This is the context-engineering pattern from Day 3 of
the course: a policy owner can update the refund rules without touching agent code or
redeploying anything.

## Built with Antigravity

The initial project scaffold — the ADK 2.0 graph workflow structure, the sub-agent
file layout, and the first pass at the triage/escalation logic — was generated through
natural-language prompts in Google's Antigravity IDE, then refined by hand for the
security guardrails, the policy-cap defense-in-depth pattern, and the unit tests. (See
the accompanying video for a walkthrough of that workflow.)

## What I'd add next

- Real deployment to Cloud Run, wired to a Pub/Sub-triggered ambient pattern instead of
  only synchronous chat turns (deliberately out of scope for this submission).
- A second guardrail pass using the LLM itself (not just regex) to catch
  paraphrased injection attempts the pattern list misses.
- Swap the in-memory mock CRM for the MCP server (`mcp_server/server.py`) as the
  default tool source, so the same agent can run against a real backend by changing
  only its transport, not its prompts.

## Conclusion

The interesting design problem here wasn't "can an LLM answer a support question" — it
was making sure the system knows, in code, where its own boundaries are: a refund cap
that can't be talked around, a classification confidence threshold that defaults to
caution, and a clean hand-off to a human whenever either of those boundaries is hit.
