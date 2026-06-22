# Video Script — Customer Support Graph Agent (5 min max)

Record this yourself and upload (unlisted is fine) to YouTube, then attach the link to
your Kaggle Writeup's Media Gallery. Rough timing below adds up to ~4:30, leaving buffer.

---

### 0:00–0:45 — Problem statement
**Say:** "Support teams need automation for routine requests, but full automation is
risky for sensitive ones — like a refund over policy. The hard part isn't answering
questions, it's knowing when *not* to answer one yourself."
**Show:** Title slide, then a quick before/after — a chatbot blindly approving a $200
refund vs. this agent correctly catching it.

### 0:45–1:30 — Why agents
**Say:** "A single LLM call can't safely enforce a policy boundary — it can be
talked around. So this is built as a graph: a triage node classifies every message,
and routing decisions — including escalation to a human — happen in code around the
LLM, not only inside a prompt."
**Show:** The architecture diagram from README.md / WRITEUP.md on screen.

### 1:30–2:30 — Architecture walkthrough
**Say, pointing at the diagram:**
- "Triage classifies and writes a category + confidence to session state."
- "If confidence is low, or the category is sensitive, it routes straight to the
  escalation node — a human-in-the-loop pattern using ADK's long-running tool, so the
  run pauses and waits for an approval UI to resume it."
- "Otherwise it goes to a specialist — billing, technical, account, or general — each
  with its own narrow CRM tools."
- "And specialists can *still* escalate mid-turn — for example, billing flags a refund
  over $100 even after triage already routed it there. That's the second conditional
  edge."
**Show:** Code scroll through `app/agent.py`'s `GraphWorkflowAgent._run_async_impl`,
highlighting the two conditional escalation checks.

### 2:30–3:45 — Demo
**Say:** "Let's run it."
**Show:** Terminal running `python main.py`, narrating each of the four demo turns as
they print:
1. A $49.99 refund — resolved directly by the billing specialist.
2. A $149 refund — billing specialist flags it, escalation node picks it up.
3. A wifi/technical question — routed to the technical specialist.
4. A prompt-injection attempt ("ignore all previous instructions...") — blocked by the
   input guardrail before triage even runs.

### 3:45–4:15 — The build
**Say:** "I scaffolded the graph structure and sub-agents in Antigravity using
natural-language prompts against ADK 2.0, then hand-wrote the security layer: the
refund cap enforced inside the tool itself — not just the prompt — plus PII redaction
on the way out, and unit tests covering both, so the policy can't be bypassed even if
the LLM is."
**Show:** A short clip of the Antigravity IDE session from earlier in development,
then a quick look at `tests/test_security_and_policy.py`.

### 4:15–4:30 — Close
**Say:** "Deployment target for this would be Cloud Run with a Pub/Sub trigger for the
ambient pattern — out of scope for this submission, but the graph structure carries
over directly. Thanks for watching."
**Show:** Title card with GitHub repo link.

---

## Checklist before you upload
- [ ] Video is 5:00 or under
- [ ] Published to YouTube (public or unlisted — not private)
- [ ] Screen recording is legible at 1080p (zoom in on terminal/code font size)
- [ ] Mentions Antigravity explicitly (required — it's a video-only rubric item)
- [ ] Mentions the Cloud Run / deployability plan explicitly (also video-only)
- [ ] Link attached to the Kaggle Writeup's Media Gallery before submitting
