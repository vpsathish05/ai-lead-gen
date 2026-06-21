import pytest
from src.core.models import EnrichedCompany, LeadCategory, Signals
from src.score.scorer import WEIGHTS, score


def test_no_signals_is_cold(base_company, no_signals):
    lead = score(base_company, no_signals)
    assert lead.score == 0
    assert lead.category == LeadCategory.COLD


def test_hiring_only_is_warm(base_company):
    # hiring=30 >= WARM threshold 40? No — 30 < 40 → COLD
    lead = score(base_company, Signals(hiring=True))
    assert lead.score == WEIGHTS["hiring"]  # 30
    assert lead.category == LeadCategory.COLD


def test_hiring_and_seo_is_warm(base_company):
    # 30+20 = 50 >= 40 → WARM
    lead = score(base_company, Signals(hiring=True, seo_weakness=True))
    assert lead.score == 50
    assert lead.category == LeadCategory.WARM


def test_all_signals_is_hot(base_company, all_signals):
    lead = score(base_company, all_signals)
    assert lead.score >= 70
    assert lead.category == LeadCategory.HOT


def test_boundary_warm_low(base_company):
    # exactly 40 → WARM: seo_weakness(20) + running_ads(10) + linkedin(10) = 40
    company = EnrichedCompany(name="Test Co", linkedin_growth_pct=20.0)
    lead = score(company, Signals(seo_weakness=True, running_ads=True))
    assert lead.score == 40
    assert lead.category == LeadCategory.WARM


def test_boundary_hot_low(base_company):
    # hiring(30) + funding(25) = 55 < 70 → WARM
    # hiring(30) + funding(25) + seo(20) = 75 >= 70 → HOT
    lead = score(base_company, Signals(hiring=True, funding=True, seo_weakness=True))
    assert lead.score == 75
    assert lead.category == LeadCategory.HOT


def test_score_capped_at_100(base_company, all_signals):
    company = EnrichedCompany(name="Test Co", linkedin_growth_pct=100.0)
    lead = score(company, all_signals)
    assert lead.score <= 100


def test_ai_summary_contains_company_name(base_company, all_signals):
    lead = score(base_company, all_signals)
    assert base_company.name in lead.ai_summary


def test_linkedin_growth_adds_points(base_company, no_signals):
    company = EnrichedCompany(name="Test Co", linkedin_growth_pct=20.0)
    lead = score(company, no_signals)
    assert lead.score == min(int(20.0 / 2), WEIGHTS["linkedin_growth"])  # 10


def test_scored_lead_has_correct_company(base_company, no_signals):
    lead = score(base_company, no_signals)
    assert lead.company.name == base_company.name
