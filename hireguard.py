#!/usr/bin/env python3
"""HireGuard — a deterministic, explainable agent toolkit for job-search agents.

Built for AGENT STACK 48 (13 Dec 2026). No API keys, no network, stdlib only.

Why deterministic? An autonomous job agent that invents eligibility, duplicates
applications, or applies below a candidate's pay floor does real harm. HireGuard
gives any LLM agent four guardrail tools it must call before acting:

  1. check_eligibility  — hard rules: batch, experience, pay floor, location
  2. dedup_key          — stable identity so the same role is never applied twice
  3. score_match        — transparent skill-overlap score with reasons
  4. referral_draft     — a truthful referral message with every required field

It also exposes the same tools over a tiny MCP-style JSON-RPC stdio server
(`python3 hireguard.py serve`) so agent frameworks can call them as tools.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass, field

# Candidate guardrails (defaults are Shruti Yadav's verified constraints).
DEFAULT_PROFILE = {
    "name": "Shruti Yadav",
    "graduation_year": 2027,
    "degree": "B.Tech ECE, IIIT Kota",
    "experience_months": 8,
    "skills": ["python", "react", "next.js", "node.js", "express", "flask",
               "javascript", "typescript", "java", "c++", "mysql",
               "postgresql", "mongodb", "rest api", "dsa", "machine learning"],
    "internship_floor_inr_month": 20000,
    "fulltime_floor_inr_lpa": 5.0,
    "excluded_locations": ["chennai"],
    "referral_email": "shrutiyadav7533@gmail.com",
    "portfolio": "https://yadavshruti6.github.io/shruti-yadav-portfolio-site/",
    "github": "https://github.com/yadavshruti6",
}


@dataclass
class Verdict:
    eligible: bool
    reasons: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


def check_eligibility(job: dict, profile: dict | None = None) -> dict:
    """Hard-rule gate. `job` keys: title, company, batch_years (list),
    min_experience_years, pay_inr_month (intern) or pay_inr_lpa (full-time),
    job_type ('internship'|'full-time'), location, paid (bool)."""
    p = {**DEFAULT_PROFILE, **(profile or {})}
    v = Verdict(eligible=True)

    if job.get("paid") is False:
        v.eligible = False
        v.reasons.append("Unpaid role — never apply.")
    batches = job.get("batch_years") or []
    if batches and p["graduation_year"] not in batches:
        v.eligible = False
        v.reasons.append(
            f"Batch {batches} excludes {p['graduation_year']} graduates.")
    min_exp = job.get("min_experience_years")
    if min_exp is not None and min_exp >= 2:
        v.eligible = False
        v.reasons.append(
            f"Requires {min_exp}+ years; candidate has "
            f"{p['experience_months']} months — hard minimum not met.")
    elif min_exp is not None and min_exp == 1:
        v.warnings.append("Asks 1 year; apply stating honest 8 months.")

    loc = (job.get("location") or "").lower()
    for bad in p["excluded_locations"]:
        if bad in loc:
            v.eligible = False
            v.reasons.append(f"Location '{job.get('location')}' is excluded.")

    # Pay floor: skip only when posted pay is entirely below the floor.
    if job.get("job_type") == "internship":
        pay_max = job.get("pay_inr_month_max", job.get("pay_inr_month"))
        if pay_max is not None and pay_max < p["internship_floor_inr_month"]:
            v.eligible = False
            v.reasons.append(
                f"Stipend tops at Rs {pay_max:,}/month, below the "
                f"Rs {p['internship_floor_inr_month']:,}/month floor.")
    else:
        pay_max = job.get("pay_inr_lpa_max", job.get("pay_inr_lpa"))
        if pay_max is not None and pay_max < p["fulltime_floor_inr_lpa"]:
            v.eligible = False
            v.reasons.append(
                f"Salary tops at {pay_max} LPA, below the "
                f"{p['fulltime_floor_inr_lpa']} LPA floor.")
    if v.eligible and not v.reasons:
        v.reasons.append("Passes batch, experience, pay-floor and location gates.")
    return asdict(v)


def dedup_key(job: dict) -> str:
    """Stable identity for a role: normalised company + title + job id/link."""
    raw = "|".join([
        re.sub(r"[^a-z0-9]+", "", (job.get("company") or "").lower()),
        re.sub(r"[^a-z0-9]+", "", (job.get("title") or "").lower()),
        str(job.get("job_id") or job.get("url") or "").strip().lower(),
    ])
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def score_match(job: dict, profile: dict | None = None) -> dict:
    p = {**DEFAULT_PROFILE, **(profile or {})}
    required = [s.lower() for s in job.get("skills", [])]
    have = {s.lower() for s in p["skills"]}
    matched = [s for s in required if s in have]
    missing = [s for s in required if s not in have]
    score = round(100 * len(matched) / len(required)) if required else 0
    return {"score_percent": score, "matched": matched, "missing": missing,
            "note": "Missing skills are reported, never invented."}


def referral_draft(job: dict, referrer: str, profile: dict | None = None) -> str:
    p = {**DEFAULT_PROFILE, **(profile or {})}
    return (
        f"Hi {referrer}, I hope you are well. I am {p['name']}, a final-year "
        f"{p['degree']} student (graduating May {p['graduation_year']}), "
        f"available to join immediately. I found the {job['title']} role at "
        f"{job['company']} (Job ID: {job.get('job_id', 'see link')}, "
        f"{job.get('url', '')}) and it matches my experience in "
        f"{', '.join(p['skills'][:5])} across two internships "
        f"({p['experience_months']} months total).\n\n"
        f"Would you be open to referring me? My resume is attached, and my "
        f"referral email is {p['referral_email']}. Portfolio: {p['portfolio']} "
        f"| GitHub: {p['github']}\n\nThank you for your time,\n{p['name']}"
    )


def run_agent(job: dict, profile: dict | None = None,
              seen_keys: set | None = None) -> dict:
    """The agent loop: plan -> call guardrail tools -> decide, with a trace."""
    trace = []
    key = dedup_key(job)
    trace.append({"tool": "dedup_key", "result": key})
    if seen_keys and key in seen_keys:
        return {"decision": "skip-duplicate", "dedup_key": key, "trace": trace}
    verdict = check_eligibility(job, profile)
    trace.append({"tool": "check_eligibility", "result": verdict})
    match = score_match(job, profile)
    trace.append({"tool": "score_match", "result": match})
    if not verdict["eligible"]:
        decision = "skip-ineligible"
    elif match["score_percent"] >= 60:
        decision = "apply"
    else:
        decision = "skip-low-match"
    return {"decision": decision, "dedup_key": key,
            "eligibility": verdict, "match": match, "trace": trace}


TOOLS = {
    "check_eligibility": check_eligibility,
    "dedup_key": lambda job, profile=None: {"dedup_key": dedup_key(job)},
    "score_match": score_match,
    "referral_draft": lambda job, profile=None: {
        "draft": referral_draft(job, job.get("referrer", "there"), profile)},
    "run_agent": run_agent,
}


def serve() -> None:
    """MCP-style JSON-RPC over stdio: {"method":"tools/call","params":
    {"name":"check_eligibility","arguments":{"job":{...}}}} per line."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            params = req.get("params", {})
            name = params.get("name")
            args = params.get("arguments", {})
            if req.get("method") == "tools/list":
                result = {"tools": sorted(TOOLS)}
            elif name in TOOLS:
                result = TOOLS[name](**args)
            else:
                raise ValueError(f"unknown tool: {name}")
            print(json.dumps({"jsonrpc": "2.0", "id": req.get("id"),
                              "result": result}), flush=True)
        except Exception as exc:  # keep the server alive on bad input
            print(json.dumps({"jsonrpc": "2.0", "id": None,
                              "error": str(exc)}), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        serve()
    elif len(sys.argv) > 1 and sys.argv[1] == "demo":
        with open(sys.argv[2]) as fh:
            jobs = json.load(fh)
        seen: set = set()
        for job in jobs:
            out = run_agent(job, seen_keys=seen)
            seen.add(out["dedup_key"])
            print(f"{job['company']} — {job['title']}: {out['decision']} "
                  f"({out.get('match', {}).get('score_percent', '-')}%) "
                  f"{out.get('eligibility', {}).get('reasons', [])}")
    else:
        print(__doc__)
