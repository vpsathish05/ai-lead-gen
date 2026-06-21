"""
Stage 2 — Enrich
Build a 360° company profile: website, LinkedIn, social, news.
"""
from src.core.models import Company, EnrichedCompany
from src.core.logging import logger


async def enrich(company: Company) -> EnrichedCompany:
    data = company.model_dump()

    data.update(await _website_analysis(company.website))
    data.update(await _linkedin_analysis(company.name))
    data.update(await _news_analysis(company.name))

    enriched = EnrichedCompany(**data)
    logger.info("enriched", company=company.name, seo_score=enriched.seo_score)
    return enriched


async def _website_analysis(url: str | None) -> dict:
    if not url:
        return {}
    # TODO: run Playwright + Lighthouse against url
    return {"seo_score": None, "mobile_friendly": None, "has_meta_pixel": None}


async def _linkedin_analysis(name: str) -> dict:
    # TODO: LinkedIn API
    return {"linkedin_growth_pct": None, "is_hiring": None}


async def _news_analysis(name: str) -> dict:
    # TODO: NewsAPI / Google News scrape
    return {"funding_amount_cr": None}
