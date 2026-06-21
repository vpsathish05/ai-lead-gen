"""
Stage 2 — Enrich
Builds company profile using SerpAPI.
BUDGET AWARE: only enriches companies with a website; skips if already enriched.
"""
import httpx
from src.core.config import settings
from src.core.logging import logger
from src.core.models import Company, EnrichedCompany

SERPAPI = "https://serpapi.com/search"


async def _google_search(client: httpx.AsyncClient, query: str) -> list[dict]:
    """1 SerpAPI credit. Returns organic results."""
    r = await client.get(SERPAPI, params={
        "engine": "google",
        "q": query,
        "api_key": settings.SERPAPI_KEY,
        "num": 5,
        "gl": "in",
        "hl": "en",
    }, timeout=15)
    r.raise_for_status()
    return r.json().get("organic_results", [])


def _has_hiring_signal(results: list[dict], company_name: str) -> bool:
    hiring_keywords = {"hiring", "careers", "jobs", "vacancy", "openings", "recruit"}
    for r in results:
        text = (r.get("title", "") + " " + r.get("snippet", "")).lower()
        if any(k in text for k in hiring_keywords):
            return True
    return False


def _has_funding_signal(results: list[dict]) -> tuple[bool, float | None]:
    funding_keywords = {"raised", "funding", "investment", "series", "crore", "million"}
    for r in results:
        text = (r.get("title", "") + " " + r.get("snippet", "")).lower()
        if any(k in text for k in funding_keywords):
            return True, None
    return False, None


def _has_expansion_signal(results: list[dict]) -> bool:
    expansion_keywords = {"expansion", "new branch", "new office", "new location", "launches", "expands", "opening", "inaugurated", "new plant", "new facility"}
    for r in results:
        text = (r.get("title", "") + " " + r.get("snippet", "")).lower()
        if any(k in text for k in expansion_keywords):
            return True
    return False


async def enrich(company: Company, use_serpapi: bool = True) -> EnrichedCompany:
    data = company.model_dump()

    # No website = definite SEO weakness, skip paid search
    if not company.website:
        data.update({"seo_score": 0, "mobile_friendly": False, "has_meta_pixel": False,
                     "is_hiring": None, "funding_amount_cr": None, "linkedin_growth_pct": None})
        enriched = EnrichedCompany(**data)
        logger.info("enriched_no_website", company=company.name)
        return enriched

    # Has website but serpapi disabled (budget protection)
    if not use_serpapi or not settings.SERPAPI_KEY:
        data.update({"seo_score": 50, "mobile_friendly": None, "has_meta_pixel": None,
                     "is_hiring": None, "funding_amount_cr": None, "linkedin_growth_pct": None})
        return EnrichedCompany(**data)

    # 3 SerpAPI credits per company (hiring + funding + expansion)
    is_hiring = False
    funding = False
    funding_cr = None
    expansion = False

    async with httpx.AsyncClient() as client:
        # Credit 1: hiring signal
        try:
            results = await _google_search(client, f'"{company.name}" hiring jobs careers India')
            is_hiring = _has_hiring_signal(results, company.name)
        except Exception as e:
            logger.warning("hiring_search_failed", company=company.name, error=str(e))

        # Credit 2: funding signal
        try:
            results = await _google_search(client, f'"{company.name}" funding raised investment India')
            funding, funding_cr = _has_funding_signal(results)
        except Exception as e:
            logger.warning("funding_search_failed", company=company.name, error=str(e))

        # Credit 3: expansion signal
        try:
            results = await _google_search(client, f'"{company.name}" expansion new branch launches India')
            expansion = _has_expansion_signal(results)
        except Exception as e:
            logger.warning("expansion_search_failed", company=company.name, error=str(e))

    data.update({
        "seo_score": 50,
        "mobile_friendly": None,
        "has_meta_pixel": None,
        "is_hiring": is_hiring,
        "is_expanding": expansion,
        "funding_amount_cr": funding_cr,
        "linkedin_growth_pct": None,
    })
    enriched = EnrichedCompany(**data)
    logger.info("enriched", company=company.name, is_hiring=is_hiring, funding=funding, expansion=expansion)
    return enriched
