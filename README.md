# customer-support-agent

A graph-workflow customer support agent built with **Google ADK 2.0**, submitted to the
*AI Agents: Intensive Vibe Coding Capstone Project* — **Agents for Business** track.

> Deployment manifests are intentionally **not** included — this build is scoped to local
> development only, per the original project requirements.

## Problem

Support teams burn time on a small set of repetitive request types (billing, account,
basic technical issues) while genuinely sensitive cases (large refunds, angry customers,
ambiguous requests) need a human and shouldn't be auto-resolved. Most simple chatbots
either over-automate (risking bad refund decisions) or under-automate (routing everything
to a queue).

## Solution

A small, explicit **graph workflow**: one triage node classifies every incoming message,
then routes it down one of two paths — a specialist node that resolves it with real tools,
or a human-in-the-loop escalation node for anything outside policy or low-confidence.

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

Specialists can themselves request escalation mid-turn (e.g. a refund above the policy
cap) by setting `needs_escalation` in session state — the graph checks for that after the
specialist runs, so escalation is a real conditional edge, not just a triage-time decision.

## Course concepts demonstrated

| Concept                          | Where                                              |
|-----------------------------------|-----------------------------------------------------|
| Multi-agent system (ADK)          | `app/agent.py`, `app/sub_agents/*`                  |
| MCP Server                        | `mcp_server/server.py`                              |
| Security / guardrails             | `app/security/guardrails.py`, `app/tools/refund_tool.py`, `tests/` |
| Agent skills (context engineering)| `app/skills/refund_policy/SKILL.md`, `app/skills/skill_loader.py` |
| Antigravity (vibe-coded build)    | see `WRITEUP.md` / `VIDEO_SCRIPT.md`                |
| Deployability (Cloud Run target)  | see `WRITEUP.md` / `VIDEO_SCRIPT.md`                |

## Project layout

```
customer-support-agent/
├── app/
│   ├── agent.py                 # GraphWorkflowAgent (root)
│   ├── sub_agents/
│   │   ├── triage_agent.py
│   │   ├── billing_agent.py
│   │   ├── technical_agent.py
│   │   ├── account_agent.py
│   │   ├── general_agent.py
│   │   └── escalation_agent.py  # human-in-the-loop node
│   ├── tools/
│   │   ├── crm_tools.py         # mock CRM lookups
│   │   └── refund_tool.py       # refund w/ hard-coded policy cap
│   ├── security/
│   │   └── guardrails.py        # prompt-injection block + PII redaction
│   └── skills/
│       ├── refund_policy/SKILL.md
│       └── skill_loader.py
├── mcp_server/
│   └── server.py                # exposes CRM tools as an MCP server
├── tests/
│   └── test_security_and_policy.py
├── main.py                      # local demo runner
├── requirements.txt
└── .env.example
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your GOOGLE_API_KEY
```

## Run the demo

```bash
python main.py
```

This sends three sample turns through the graph: a billing refund request, a technical
issue, and a prompt-injection attempt — so you can see the triage routing, specialist
tool use, and the input guardrail all in one run.

## Run the tests (no API key needed)

```bash
pytest tests/
```

These cover the parts of the system that are deterministic by design: the refund policy
cap (enforced in code, not just in the prompt) and the PII redaction regexes.

## Run the MCP server standalone

```bash
python mcp_server/server.py
```

This exposes `get_invoice`, `list_recent_charges`, and `get_account` over MCP (stdio
transport) so the same CRM tools could be consumed by this agent — or any other
MCP-compatible client — over a process boundary instead of a direct Python import.

## Notes on the ADK API surface

This was built against the ADK 2.0 patterns covered in the course (custom `BaseAgent`
subclasses, `LlmAgent`, `FunctionTool` / `LongRunningFunctionTool`, session `state`).
If you're on a different ADK release and an import path has shifted, check the current
docs — the architecture and routing logic will carry over with minor renames.
