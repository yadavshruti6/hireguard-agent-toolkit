# HireGuard — Guardrail Toolkit for Job-Search Agents

**AGENT STACK 48 · Tools & Toolkits for AI Agents track · Built 13 Dec 2026**

Autonomous job agents fail in predictable, harmful ways: they apply to roles the
candidate is not eligible for, apply twice to the same role, chase below-floor
pay, and send referral messages missing the Job ID or resume. HireGuard is a
small, deterministic toolkit an LLM agent must call **before** it acts — so the
guardrails are code, not prompt hopes.

## Tools

| Tool | What it guarantees |
|---|---|
| `check_eligibility` | Hard gate on batch year, experience minimum, pay floor (₹20k/month intern · ₹5 LPA full-time; a range that *reaches* the floor passes), excluded locations, unpaid roles |
| `dedup_key` | Stable SHA identity per role — the same job is never applied to twice |
| `score_match` | Transparent skill-overlap % with matched/missing lists; missing skills are reported, never invented |
| `referral_draft` | One polite message carrying exact title, Job ID, official link, referral email, portfolio and GitHub |
| `run_agent` | The loop: dedup → eligibility → match → decision, with a full tool trace |

## Run it (₹0, no API keys, Python stdlib only)

```bash
python3 hireguard.py demo examples/jobs.json
python3 hireguard.py serve        # MCP-style JSON-RPC tool server over stdio
python3 -m pytest tests -q        # 6 tests
```

Demo output: an eligible ₹80k/month SDE intern role → `apply (100%)`; a
₹2k/month marketing intern role → `skip-ineligible` (below floor); a 2024-batch
3-year senior role → `skip-ineligible` (batch + experience), each with reasons.

## Design choices

- **Deterministic over generative** for anything that can harm the candidate:
  eligibility, dedup and pay floors are rules, not model judgement.
- **Explainable**: every decision returns human-readable reasons and a trace.
- **Honest by construction**: the profile is verified facts only; the scorer
  names missing skills instead of claiming them.

Author: Shruti Yadav — B.Tech ECE, IIIT Kota (May 2027) ·
[GitHub](https://github.com/yadavshruti6) ·
[Portfolio](https://yadavshruti6.github.io/shruti-yadav-portfolio-site/)
