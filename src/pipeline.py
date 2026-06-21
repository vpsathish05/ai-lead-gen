"""
Discover → Enrich → Detect → Score → Push → Trigger
Budget-aware: SerpAPI enrichment capped per run, skipped for no-website companies.
"""
import asyncio
from src.core.database import AsyncSessionLocal
from src.core.db_ops import upsert_company, upsert_enriched, upsert_signals, upsert_scored_lead
from src.core.logging import configure_logging, logger
from src.detect.signals import detect
from src.discover.sources import SOURCES
from src.enrich.enricher import enrich
from src.push.crm import push_lead
from src.score.scorer import score
from src.score.ai_summary import generate_summary
from src.trigger.outreach import trigger


def _domain(website: str | None) -> str | None:
    if not website:
        return None
    return website.replace("https://", "").replace("http://", "").split("/")[0]


async def _process_company(db, company, use_serpapi: bool) -> None:
    company_id = await upsert_company(
        db, company.name, _domain(company.website),
        industry=company.industry, location=company.location, source=company.source,
    )
    try:
        enriched = await enrich(company, use_serpapi=use_serpapi)
        await upsert_enriched(db, company_id, enriched)
        signals = detect(enriched)
        await upsert_signals(db, company_id, signals)
        lead = score(enriched, signals)
        # Generate real AI summary if OpenAI key is set
        lead.ai_summary = await generate_summary(enriched, signals, lead.score, lead.category.value)
        await upsert_scored_lead(db, company_id, lead)
        await push_lead(lead)
        await trigger(lead)
    except Exception as e:
        logger.error("company_failed", company=company.name, error=str(e))


async def run_pipeline(enrich_limit: int = 20) -> None:
    configure_logging()
    logger.info("pipeline_start", enrich_limit=enrich_limit)
    serpapi_used = 0

    async with AsyncSessionLocal() as db:
        for source in SOURCES:
            try:
                async for company in source.fetch():
                    # Only spend SerpAPI credits on companies with a website, up to limit
                    use_serpapi = bool(company.website) and serpapi_used < enrich_limit
                    if use_serpapi:
                        serpapi_used += 1  # each company costs 2 credits (hiring + funding)
                    await _process_company(db, company, use_serpapi)
            except NotImplementedError:
                logger.warning("source_not_implemented", source=type(source).__name__)
            except Exception as e:
                logger.error("source_failed", source=type(source).__name__, error=str(e))

    logger.info("pipeline_complete", serpapi_credits_used=serpapi_used * 2)


if __name__ == "__main__":
    asyncio.run(run_pipeline())
