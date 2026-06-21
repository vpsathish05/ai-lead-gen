"""
Stage 2 — Enrich
Builds company profile using SerpAPI + SEO check.
Returns evidence for each signal detected.
"""
import httpx
from src.core.config import settings
from src.core.logging import logger
from src.core.models import Company, EnrichedCompany
from src.enrich.seo_check import check_seo

SERPAPI = "https://serpapi.com/search"


async def _google_search(client: httpx.AsyncClient, query: str) -> dict:
    """1 SerpAPI credit. Returns full response (organic + ads)."""
    r = await client.get(SERPAPI, params={
        "engine": "google",
        "q": query,
        "api_key": settings.SERPAPI_KEY,
        "num": 5,
        "gl": "in",
        "hl": "en",
    }, timeout=15)
    r.raise_for_status()
    return r.json()


def _detect_hiring(results: list[dict]) -> tuple[bool, str, str | None]:
    keywords = {"hiring", "careers", "jobs", "vacancy", "openings", "recruit", "walk-in", "apply now"}
    for r in results:
        text = (r.get("title", "") + " " + r.get("snippet", "")).lower()
        if any(k in text for k in keywords):
            return True, r.get("snippet", "")[:120], r.get("link")
    return False, "", None


def _detect_funding(results: list[dict]) -> tuple[bool, str, str | None]:
    keywords = {"raised", "funding", "investment", "series", "crore", "million",
                "acquires", "acquired", "bags order", "wins contract", "revenue",
                "turnover", "backed by", "valuation", "secures"}
    for r in results:
        text = (r.get("title", "") + " " + r.get("snippet", "")).lower()
        if any(k in text for k in keywords):
            return True, r.get("snippet", "")[:120], r.get("link")
    return False, "", None


def _detect_expansion(results: list[dict]) -> tuple[bool, str, str | None]:
    keywords = {"expansion", "new branch", "new office", "new location", "launches",
                "expands", "opening", "inaugurated", "new plant", "new facility",
                "partnership", "new client", "new product", "award", "showroom",
                "enters market", "ties up", "signs deal", "mou"}
    for r in results:
        text = (r.get("title", "") + " " + r.get("snippet", "")).lower()
        if any(k in text for k in keywords):
            return True, r.get("snippet", "")[:120], r.get("link")
    return False, "", None


def _detect_ads(response: dict) -> tuple[bool, str]:
    ads = response.get("ads", [])
    if ads:
        return True, f"Running {len(ads)} Google Ad(s): \"{ads[0].get('title', '')[:60]}\""
    return False, ""


# Stored as enrichment metadata, passed to scorer
class EnrichResult:
    def __init__(self):
        self.is_hiring = False
        self.hiring_evidence = ""
        self.hiring_url = None
        self.is_funded = False
        self.funding_evidence = ""
        self.funding_url = None
        self.is_expanding = False
        self.expansion_evidence = ""
        self.expansion_url = None
        self.running_ads = False
        self.ads_evidence = ""
        self.seo_score = 0
        self.seo_evidence = ""
        self.mobile_friendly = False
        self.has_meta_pixel = False


async def enrich(company: Company, use_serpapi: bool = True) -> tuple[EnrichedCompany, EnrichResult]:
    data = company.model_dump()
    er = EnrichResult()

    # No website = definite SEO weakness
    if not company.website:
        er.seo_score = 0
        er.seo_evidence = "No website found"
        data.update({"seo_score": 0, "mobile_friendly": False, "has_meta_pixel": False,
                     "is_hiring": None, "is_expanding": None, "funding_amount_cr": None, "linkedin_growth_pct": None})
        return EnrichedCompany(**data), er

    # SEO check (free, always runs)
    seo = await check_seo(company.website)
    er.seo_score = seo["seo_score"]
    er.mobile_friendly = seo["mobile_friendly"]
    er.has_meta_pixel = seo["has_meta_pixel"]
    missing = []
    if seo["seo_score"] < 50:
        if seo["seo_score"] < 30:
            missing.append("poor overall SEO")
        if not seo["mobile_friendly"]:
            missing.append("not mobile friendly")
        er.seo_evidence = f"Score {seo['seo_score']}/100 — {', '.join(missing) if missing else 'below threshold'}"
    else:
        er.seo_evidence = f"Score {seo['seo_score']}/100 — acceptable"

    if not use_serpapi or not settings.SERPAPI_KEY:
        data.update({**seo, "is_hiring": None, "is_expanding": None, "funding_amount_cr": None, "linkedin_growth_pct": None})
        return EnrichedCompany(**data), er

    # SerpAPI enrichment (3-4 credits)
    async with httpx.AsyncClient() as client:
        # Credit 1: hiring
        try:
            resp = await _google_search(client, f'"{company.name}" hiring jobs careers India')
            er.is_hiring, er.hiring_evidence, er.hiring_url = _detect_hiring(resp.get("organic_results", []))
        except Exception as e:
            logger.warning("hiring_search_failed", company=company.name, error=str(e))

        # Credit 2: funding
        try:
            resp = await _google_search(client, f'"{company.name}" funding investment revenue contract India')
            er.is_funded, er.funding_evidence, er.funding_url = _detect_funding(resp.get("organic_results", []))
        except Exception as e:
            logger.warning("funding_search_failed", company=company.name, error=str(e))

        # Credit 3: expansion
        try:
            resp = await _google_search(client, f'"{company.name}" expansion launches partnership new India')
            er.is_expanding, er.expansion_evidence, er.expansion_url = _detect_expansion(resp.get("organic_results", []))
        except Exception as e:
            logger.warning("expansion_search_failed", company=company.name, error=str(e))

        # Credit 4: running ads (reuse brand search)
        try:
            resp = await _google_search(client, f'{company.name}')
            er.running_ads, er.ads_evidence = _detect_ads(resp)
        except Exception as e:
            logger.warning("ads_check_failed", company=company.name, error=str(e))

    data.update({
        **seo,
        "is_hiring": er.is_hiring,
        "is_expanding": er.is_expanding,
        "funding_amount_cr": None,
        "linkedin_growth_pct": None,
    })
    enriched = EnrichedCompany(**data)
    logger.info("enriched", company=company.name, hiring=er.is_hiring, funding=er.is_funded,
                expansion=er.is_expanding, ads=er.running_ads, seo=er.seo_score)
    return enriched, er
