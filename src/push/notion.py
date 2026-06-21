"""Push scored leads to Notion as pages with rich content blocks."""
from notion_client import AsyncClient
from src.core.config import settings
from src.core.logging import logger
from src.core.models import ScoredLead

_client: AsyncClient | None = None


def _get_client() -> AsyncClient:
    global _client
    if _client is None:
        _client = AsyncClient(auth=settings.NOTION_TOKEN, notion_version="2022-06-28")
    return _client


def _text(content: str) -> dict:
    return {"type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": content}}]}}


def _heading(content: str) -> dict:
    return {"type": "heading_2", "heading_2": {"rich_text": [{"type": "text", "text": {"content": content}}]}}


def _divider() -> dict:
    return {"type": "divider", "divider": {}}


async def push_to_notion(lead: ScoredLead) -> str:
    """Create a page in the Notion leads database. Returns the new page ID."""
    client = _get_client()
    signals = [k for k, v in lead.signals.model_dump().items() if v]

    response = await client.pages.create(
        parent={"database_id": settings.NOTION_LEADS_DB},
        properties={
            "Name": {"title": [{"text": {"content": lead.company.name}}]},
        },
        children=[
            _heading("Lead Summary"),
            _text(f"Score: {lead.score}/100  |  Category: {lead.category.value.upper()}"),
            _text(f"Industry: {lead.company.industry or 'N/A'}"),
            _text(f"Website: {lead.company.website or 'N/A'}"),
            _text(f"Location: {lead.company.location or 'N/A'}"),
            _text(f"Source: {lead.company.source or 'N/A'}"),
            _divider(),
            _heading("Signals Detected"),
            _text(", ".join(signals) if signals else "No signals detected"),
            _divider(),
            _heading("AI Summary"),
            _text(lead.ai_summary or ""),
            _divider(),
            _heading("Status"),
            _text("New — awaiting outreach"),
        ],
    )
    page_id = response["id"]
    logger.info("notion_pushed", company=lead.company.name, page_id=page_id)
    return page_id
