"""
Stage 5 — Push
Send qualified leads (HOT + WARM) to CRM systems.
"""
from abc import ABC, abstractmethod
from src.core.models import LeadCategory, ScoredLead
from src.core.config import settings
from src.core.logging import logger


class CRMAdapter(ABC):
    @abstractmethod
    async def push(self, lead: ScoredLead) -> str:
        """Push lead to CRM. Returns CRM record ID."""
        ...


class SalesforceAdapter(CRMAdapter):
    async def push(self, lead: ScoredLead) -> str:
        # TODO: simple_salesforce integration
        raise NotImplementedError


class HubSpotAdapter(CRMAdapter):
    async def push(self, lead: ScoredLead) -> str:
        # TODO: hubspot-api-client integration
        raise NotImplementedError


class ZohoAdapter(CRMAdapter):
    async def push(self, lead: ScoredLead) -> str:
        # TODO: Zoho CRM REST API
        raise NotImplementedError


_ADAPTERS: list[CRMAdapter] = [
    SalesforceAdapter(),
    HubSpotAdapter(),
    ZohoAdapter(),
]

from src.push.notion import push_to_notion

PUSH_CATEGORIES = {LeadCategory.HOT, LeadCategory.WARM}


async def push_lead(lead: ScoredLead) -> None:
    if lead.category not in PUSH_CATEGORIES:
        logger.debug("skipped_push", company=lead.company.name, category=lead.category)
        return

    # Notion (active)
    try:
        await push_to_notion(lead)
    except Exception as e:
        logger.error("notion_push_failed", company=lead.company.name, error=str(e))

    # CRM adapters (wired when keys are available)
    for adapter in _ADAPTERS:
        try:
            record_id = await adapter.push(lead)
            logger.info("pushed_to_crm", adapter=type(adapter).__name__, record_id=record_id)
        except NotImplementedError:
            pass
        except Exception as e:
            logger.error("crm_push_failed", adapter=type(adapter).__name__, error=str(e))
