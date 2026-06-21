"""Upsert helpers for all pipeline stages."""
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.models import EnrichedCompany, ScoredLead, Signals
from src.core.tables import (
    CompanyRow, EnrichedCompanyRow, FeedbackRow, SignalsRow, ScoredLeadRow,
)


async def upsert_company(db: AsyncSession, name: str, domain: str | None, **kwargs) -> int:
    """Insert or update company by domain. Returns company_id."""
    stmt = (
        insert(CompanyRow)
        .values(name=name, domain=domain, **kwargs)
        .on_conflict_do_update(
            constraint="uq_companies_domain",
            set_={k: v for k, v in kwargs.items()} | {"name": name},
        )
        .returning(CompanyRow.id)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.scalar_one()


async def upsert_enriched(db: AsyncSession, company_id: int, data: EnrichedCompany) -> None:
    stmt = (
        insert(EnrichedCompanyRow)
        .values(
            company_id=company_id,
            seo_score=data.seo_score,
            mobile_friendly=data.mobile_friendly,
            has_meta_pixel=data.has_meta_pixel,
            linkedin_growth_pct=data.linkedin_growth_pct,
            is_hiring=data.is_hiring,
            funding_amount_cr=data.funding_amount_cr,
        )
        .on_conflict_do_update(
            index_elements=["company_id"],
            set_=dict(
                seo_score=data.seo_score,
                mobile_friendly=data.mobile_friendly,
                has_meta_pixel=data.has_meta_pixel,
                linkedin_growth_pct=data.linkedin_growth_pct,
                is_hiring=data.is_hiring,
                funding_amount_cr=data.funding_amount_cr,
            ),
        )
    )
    await db.execute(stmt)
    await db.commit()


async def upsert_signals(db: AsyncSession, company_id: int, signals: Signals) -> None:
    stmt = (
        insert(SignalsRow)
        .values(company_id=company_id, **signals.model_dump())
        .on_conflict_do_update(
            index_elements=["company_id"],
            set_=signals.model_dump(),
        )
    )
    await db.execute(stmt)
    await db.commit()


async def upsert_scored_lead(db: AsyncSession, company_id: int, lead: ScoredLead) -> None:
    import json
    details_json = json.dumps([d.model_dump() for d in lead.signal_details]) if lead.signal_details else None
    stmt = (
        insert(ScoredLeadRow)
        .values(
            company_id=company_id,
            score=lead.score,
            category=lead.category.value,
            ai_summary=lead.ai_summary,
            signal_details=details_json,
        )
        .on_conflict_do_update(
            index_elements=["company_id"],
            set_=dict(score=lead.score, category=lead.category.value, ai_summary=lead.ai_summary, signal_details=details_json),
        )
    )
    await db.execute(stmt)
    await db.commit()


async def insert_feedback(
    db: AsyncSession, company_id: int, converted: bool, outcome: str | None = None
) -> None:
    await db.execute(
        insert(FeedbackRow).values(
            company_id=company_id, converted=converted, outcome=outcome
        )
    )
    await db.commit()
