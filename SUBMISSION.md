# AGENT STACK 48 — submission draft (ready to paste on lablab)

**Event:** https://lablab.build/ai-hackathons/agent-stack-48-ai-agents-hackathon
**Official window (checked 13 Dec 17:49 IST):** ends 13 Dec 16:00 UTC = **9:30 PM IST**
(not 8:30 PM as earlier notes said).
**Registration:** completed 11 Dec via GitHub sign-in (yadavshruti6), participation approved.
**Known blocker:** creating/joining a team required connecting a Discord account
(deferred 11 Dec; fresh Discord on 7861 was authorised). Check the dashboard
first — if solo submission is allowed, submit directly; if a team is mandatory,
the Discord connect is the one step needed.

**Project name:** HireGuard — Guardrail Toolkit for Job-Search Agents
**Track:** Tools & Toolkits for AI Agents (MCP/API/SDK)
**Tagline:** Deterministic guardrail tools an AI job agent must call before it
applies — eligibility, dedup, pay-floor and honest referral drafts.

**Description:** Autonomous job agents apply to ineligible roles, duplicate
applications, chase below-floor pay and send incomplete referral messages.
HireGuard gives any agent five tools — check_eligibility, dedup_key,
score_match, referral_draft, run_agent — exposed as a Python library and an
MCP-style JSON-RPC stdio server. Every decision is explainable with reasons and
a tool trace. No API keys, stdlib only, 6 tests passing.

**Tech:** Python 3 (stdlib), JSON-RPC, pytest
**Code:** this folder (hireguard.py, tests/, examples/) — push to a new public
repo `yadavshruti6/hireguard-agent-toolkit` before submitting, then paste that
URL here. Do NOT submit the pre-existing edxso/OpenCrewBot work as this event's
project — HireGuard was built fresh on 13 Dec for this hackathon.
**Demo:** `python3 hireguard.py demo examples/jobs.json` (output in README).
