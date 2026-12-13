import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from hireguard import check_eligibility, dedup_key, run_agent, referral_draft

BASE = {"title": "SDE Intern", "company": "Acme", "job_id": "123",
        "url": "https://example.com/jobs/123", "job_type": "internship",
        "batch_years": [2027], "min_experience_years": 0,
        "pay_inr_month": 40000, "location": "Bengaluru", "paid": True,
        "skills": ["python", "react", "flask"]}

def test_eligible_role_passes():
    assert check_eligibility(BASE)["eligible"] is True

def test_wrong_batch_blocked():
    assert check_eligibility({**BASE, "batch_years": [2024]})["eligible"] is False

def test_below_floor_blocked_but_straddling_range_passes():
    assert check_eligibility({**BASE, "pay_inr_month": 10000})["eligible"] is False
    assert check_eligibility({**BASE, "pay_inr_month": 10000,
                              "pay_inr_month_max": 20000})["eligible"] is True

def test_two_year_minimum_and_chennai_blocked():
    assert check_eligibility({**BASE, "min_experience_years": 2})["eligible"] is False
    assert check_eligibility({**BASE, "location": "Chennai"})["eligible"] is False

def test_duplicate_detected():
    key = dedup_key(BASE)
    assert run_agent(BASE, seen_keys={key})["decision"] == "skip-duplicate"
    assert run_agent(BASE)["decision"] == "apply"

def test_referral_draft_has_all_fields():
    draft = referral_draft(BASE, "Priya")
    for needle in ["SDE Intern", "Acme", "123", "shrutiyadav7533@gmail.com"]:
        assert needle in draft
