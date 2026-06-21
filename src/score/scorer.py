"""
Stage 4 — Score
Calculate purchase-intent score and assign lead category.
"""
from src.core.models import EnrichedCompany, LeadCategory, Signals, ScoredLead, SignalEvidence
from src.core.config import settings
from src.core.logging import logger

WEIGHTS = {
    "hiring": 30,
    "funding": 25,
    "expansion": 15,
    "seo_weakness": 20,
    "running_ads": 10,
    "linkedin_growth": 10,
}


def _ai_summary(company: EnrichedCompany, signals: Signals, score: int) -> str:
    """Fallback template — real AI summary called async from pipeline."""
    active = [k for k, v in signals.model_dump().items() if v]
    return (
        f"{company.name} shows signals: {', '.join(active) or 'none'}. "
        f"Lead score {score}/100. "
        f"{'High' if score >= settings.HOT_LEAD_THRESHOLD else 'Moderate'} "
        "likelihood of purchasing digital marketing services within 90 days."
    )


def score(company: EnrichedCompany, signals: Signals, signal_details: list[SignalEvidence] | None = None) -> ScoredLead:
    pts = 0
    if signals.hiring:
        pts += WEIGHTS["hiring"]
    if signals.funding:
        pts += WEIGHTS["funding"]
    if signals.expansion:
        pts += WEIGHTS["expansion"]
    if signals.seo_weakness:
        pts += WEIGHTS["seo_weakness"]
    if signals.running_ads:
        pts += WEIGHTS["running_ads"]
    if company.linkedin_growth_pct:
        pts += min(int(company.linkedin_growth_pct / 2), WEIGHTS["linkedin_growth"])

    pts = min(pts, 100)

    if pts >= settings.HOT_LEAD_THRESHOLD:
        category = LeadCategory.HOT
    elif pts >= settings.WARM_LEAD_THRESHOLD:
        category = LeadCategory.WARM
    else:
        category = LeadCategory.COLD

    lead = ScoredLead(
        company=company,
        signals=signals,
        score=pts,
        category=category,
        ai_summary=_ai_summary(company, signals, pts),
        signal_details=signal_details or [],
    )
    logger.info("scored", company=company.name, score=pts, category=category)
    return lead
