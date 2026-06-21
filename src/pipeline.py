"""
Main pipeline orchestrator.
Discover → Enrich → Detect → Score → Push → Trigger
"""
import asyncio
from src.discover.sources import SOURCES
from src.enrich.enricher import enrich
from src.detect.signals import detect
from src.score.scorer import score
from src.push.crm import push_lead
from src.trigger.outreach import trigger
from src.core.logging import logger, configure_logging


async def run_pipeline() -> None:
    configure_logging()
    logger.info("pipeline_start")

    for source in SOURCES:
        try:
            async for company in source.fetch():
                try:
                    enriched = await enrich(company)
                    signals = detect(enriched)
                    lead = score(enriched, signals)
                    await push_lead(lead)
                    await trigger(lead)
                except Exception as e:
                    logger.error("company_failed", company=company.name, error=str(e))
        except NotImplementedError:
            logger.warning("source_not_implemented", source=type(source).__name__)

    logger.info("pipeline_complete")


if __name__ == "__main__":
    asyncio.run(run_pipeline())
