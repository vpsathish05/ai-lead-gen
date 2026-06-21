"""
Stage 6 — Trigger
Automate outreach actions based on lead category.
Feedback (converted / rejected) is written back for model learning.
"""
from src.core.models import LeadCategory, ScoredLead
from src.core.logging import logger


async def trigger(lead: ScoredLead) -> None:
    match lead.category:
        case LeadCategory.HOT:
            await _hot_actions(lead)
        case LeadCategory.WARM:
            await _warm_actions(lead)
        case LeadCategory.COLD:
            await _cold_actions(lead)


async def _hot_actions(lead: ScoredLead) -> None:
    logger.info("trigger_hot", company=lead.company.name)
    # TODO: create sales task in CRM
    # TODO: send personalised email via SendGrid / SES
    # TODO: notify SDR via Slack


async def _warm_actions(lead: ScoredLead) -> None:
    logger.info("trigger_warm", company=lead.company.name)
    # TODO: enrol in nurture email sequence
    # TODO: add to retargeting audience in Meta / Google Ads


async def _cold_actions(lead: ScoredLead) -> None:
    logger.info("trigger_cold", company=lead.company.name)
    # TODO: schedule re-evaluation task (weekly)


async def record_feedback(company_id: int, converted: bool, outcome: str | None = None) -> None:
    """Write conversion outcome — feeds scorer retraining."""
    from src.core.database import AsyncSessionLocal
    from src.core.db_ops import insert_feedback
    async with AsyncSessionLocal() as db:
        await insert_feedback(db, company_id, converted, outcome)
    logger.info("feedback_recorded", company_id=company_id, converted=converted, outcome=outcome)
