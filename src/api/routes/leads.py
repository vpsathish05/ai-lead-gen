from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.database import get_db
from src.core.tables import CompanyRow, EnrichedCompanyRow, FeedbackRow, SignalsRow, ScoredLeadRow

router = APIRouter(prefix="/leads", tags=["leads"])


def _lead_dict(c, e, sig, sl) -> dict:
    import json
    signal_details = []
    if sl and sl.signal_details:
        try:
            signal_details = json.loads(sl.signal_details)
        except (json.JSONDecodeError, TypeError):
            pass
    return {
        "id": c.id,
        "name": c.name,
        "industry": c.industry,
        "location": c.location,
        "website": c.domain,
        "source": c.source,
        "score": sl.score if sl else None,
        "category": sl.category if sl else None,
        "ai_summary": sl.ai_summary if sl else None,
        "scored_at": sl.scored_at.isoformat() if sl and sl.scored_at else None,
        "signal_details": signal_details,
        "signals": {
            "hiring": sig.hiring if sig else False,
            "funding": sig.funding if sig else False,
            "expansion": sig.expansion if sig else False,
            "seo_weakness": sig.seo_weakness if sig else False,
            "running_ads": sig.running_ads if sig else False,
        } if sig else {},
        "enrichment": {
            "seo_score": e.seo_score if e else None,
            "is_hiring": e.is_hiring if e else None,
            "funding_amount_cr": e.funding_amount_cr if e else None,
            "linkedin_growth_pct": e.linkedin_growth_pct if e else None,
        } if e else {},
    }


@router.get("")
async def list_leads(
    category: str | None = Query(None),
    industry: str | None = Query(None),
    min_score: int = Query(0),
    limit: int = Query(50),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
):
    q = (
        select(CompanyRow, EnrichedCompanyRow, SignalsRow, ScoredLeadRow)
        .outerjoin(EnrichedCompanyRow, CompanyRow.id == EnrichedCompanyRow.company_id)
        .outerjoin(SignalsRow, CompanyRow.id == SignalsRow.company_id)
        .outerjoin(ScoredLeadRow, CompanyRow.id == ScoredLeadRow.company_id)
    )
    if category:
        q = q.where(ScoredLeadRow.category == category)
    if industry:
        q = q.where(CompanyRow.industry.ilike(f"%{industry}%"))
    if min_score:
        q = q.where(ScoredLeadRow.score >= min_score)
    q = q.order_by(ScoredLeadRow.score.desc().nullslast()).limit(limit).offset(offset)
    rows = (await db.execute(q)).all()
    return [_lead_dict(*r) for r in rows]


@router.get("/stats")
async def stats(db: AsyncSession = Depends(get_db)):
    # category counts
    cat_rows = (await db.execute(
        select(ScoredLeadRow.category, func.count()).group_by(ScoredLeadRow.category)
    )).all()
    # signal counts
    sig_rows = (await db.execute(
        select(
            func.count().filter(SignalsRow.hiring).label("hiring"),
            func.count().filter(SignalsRow.funding).label("funding"),
            func.count().filter(SignalsRow.expansion).label("expansion"),
            func.count().filter(SignalsRow.seo_weakness).label("seo_weakness"),
            func.count().filter(SignalsRow.running_ads).label("running_ads"),
        )
    )).one()
    # score buckets
    score_rows = (await db.execute(
        select(ScoredLeadRow.score, func.count()).group_by(ScoredLeadRow.score).order_by(ScoredLeadRow.score)
    )).all()
    total = (await db.execute(select(func.count()).select_from(CompanyRow))).scalar()
    return {
        "total_companies": total,
        "by_category": {r[0]: r[1] for r in cat_rows},
        "signals": dict(sig_rows._mapping),
        "score_distribution": [{"score": r[0], "count": r[1]} for r in score_rows],
    }


@router.get("/{lead_id}")
async def get_lead(lead_id: int, db: AsyncSession = Depends(get_db)):
    row = (await db.execute(
        select(CompanyRow, EnrichedCompanyRow, SignalsRow, ScoredLeadRow)
        .outerjoin(EnrichedCompanyRow, CompanyRow.id == EnrichedCompanyRow.company_id)
        .outerjoin(SignalsRow, CompanyRow.id == SignalsRow.company_id)
        .outerjoin(ScoredLeadRow, CompanyRow.id == ScoredLeadRow.company_id)
        .where(CompanyRow.id == lead_id)
    )).one_or_none()
    if not row:
        from fastapi import HTTPException
        raise HTTPException(404, "Lead not found")
    return _lead_dict(*row)


@router.post("/{lead_id}/feedback")
async def feedback(
    lead_id: int,
    outcome: str = Query(..., description="won | lost | no_reply | meeting_booked"),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy.dialects.postgresql import insert
    converted = outcome in ("won", "meeting_booked")
    await db.execute(
        insert(FeedbackRow).values(company_id=lead_id, converted=converted, outcome=outcome)
    )
    await db.commit()
    return {"status": "recorded", "company_id": lead_id, "outcome": outcome}
