"""
Stage 3 — Detect
Identify buying signals from enriched company profile.
"""
from src.core.models import EnrichedCompany, Signals


def detect(company: EnrichedCompany) -> Signals:
    return Signals(
        hiring=bool(company.is_hiring),
        funding=bool(company.funding_amount_cr and company.funding_amount_cr > 0),
        expansion=False,  # TODO: derive from news analysis
        seo_weakness=bool(company.seo_score is not None and company.seo_score < 50),
        running_ads=False,  # TODO: derive from ad-spend analysis
    )
