"""Generate real AI summaries using OpenAI. Falls back to template if key missing or call fails."""
from openai import AsyncOpenAI
from src.core.config import settings
from src.core.logging import logger
from src.core.models import EnrichedCompany, Signals

_client = None


def _get_client() -> AsyncOpenAI | None:
    global _client
    if not settings.OPENAI_API_KEY:
        return None
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    return _client


async def generate_summary(company: EnrichedCompany, signals: Signals, score: int, category: str) -> str:
    client = _get_client()
    if not client:
        return _fallback(company, signals, score)

    active = [k for k, v in signals.model_dump().items() if v]
    prompt = (
        f"You are a B2B sales intelligence assistant. Write a 2-3 sentence actionable sales insight for this lead.\n\n"
        f"Company: {company.name}\n"
        f"Industry: {company.industry or 'Unknown'}\n"
        f"Location: {company.location or 'India'}\n"
        f"Website: {company.website or 'None'}\n"
        f"Signals detected: {', '.join(active) or 'none'}\n"
        f"Lead score: {score}/100 ({category.upper()})\n\n"
        f"Write a concise, actionable summary explaining why this company is a good lead "
        f"and suggest the best approach angle for a digital marketing agency."
    )

    try:
        resp = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.7,
        )
        summary = resp.choices[0].message.content.strip()
        logger.info("ai_summary_generated", company=company.name)
        return summary
    except Exception as e:
        logger.warning("ai_summary_failed", company=company.name, error=str(e))
        return _fallback(company, signals, score)


def _fallback(company: EnrichedCompany, signals: Signals, score: int) -> str:
    active = [k for k, v in signals.model_dump().items() if v]
    return (
        f"{company.name} shows signals: {', '.join(active) or 'none'}. "
        f"Lead score {score}/100. "
        f"{'High' if score >= settings.HOT_LEAD_THRESHOLD else 'Moderate'} "
        "likelihood of purchasing digital marketing services within 90 days."
    )
