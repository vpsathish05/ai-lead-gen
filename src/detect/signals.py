"""
Stage 3 — Detect
Identify buying signals from enriched company profile + enrich result.
"""
from src.core.models import EnrichedCompany, Signals, SignalEvidence
from src.enrich.enricher import EnrichResult
from src.score.scorer import WEIGHTS


def detect(company: EnrichedCompany, er: EnrichResult) -> tuple[Signals, list[SignalEvidence]]:
    signals = Signals(
        hiring=bool(er.is_hiring),
        funding=bool(er.is_funded),
        expansion=bool(er.is_expanding),
        seo_weakness=bool(company.seo_score is not None and company.seo_score < 50),
        running_ads=bool(er.running_ads),
    )

    details = [
        SignalEvidence(
            signal="hiring", triggered=signals.hiring,
            score_contribution=WEIGHTS["hiring"] if signals.hiring else 0,
            evidence=er.hiring_evidence or "No hiring activity found",
            source_url=er.hiring_url,
        ),
        SignalEvidence(
            signal="funding", triggered=signals.funding,
            score_contribution=WEIGHTS["funding"] if signals.funding else 0,
            evidence=er.funding_evidence or "No funding/contract news found",
            source_url=er.funding_url,
        ),
        SignalEvidence(
            signal="expansion", triggered=signals.expansion,
            score_contribution=WEIGHTS["expansion"] if signals.expansion else 0,
            evidence=er.expansion_evidence or "No expansion activity found",
            source_url=er.expansion_url,
        ),
        SignalEvidence(
            signal="seo_weakness", triggered=signals.seo_weakness,
            score_contribution=WEIGHTS["seo_weakness"] if signals.seo_weakness else 0,
            evidence=er.seo_evidence,
        ),
        SignalEvidence(
            signal="running_ads", triggered=signals.running_ads,
            score_contribution=WEIGHTS["running_ads"] if signals.running_ads else 0,
            evidence=er.ads_evidence or "No Google Ads detected",
        ),
    ]

    return signals, details
