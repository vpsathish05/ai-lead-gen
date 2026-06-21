"""SQLAlchemy ORM tables — one per pipeline stage."""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import Base

_now = datetime.utcnow


class CompanyRow(Base):
    __tablename__ = "companies"
    __table_args__ = (UniqueConstraint("domain", name="uq_companies_domain"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[str | None] = mapped_column(String(255))        # dedup key
    industry: Mapped[str | None] = mapped_column(String(100))
    location: Mapped[str | None] = mapped_column(String(255))
    employee_count: Mapped[int | None] = mapped_column(Integer)
    revenue_cr: Mapped[float | None] = mapped_column(Float)
    source: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class EnrichedCompanyRow(Base):
    __tablename__ = "enriched_companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), unique=True, nullable=False)
    seo_score: Mapped[int | None] = mapped_column(Integer)
    mobile_friendly: Mapped[bool | None] = mapped_column(Boolean)
    has_meta_pixel: Mapped[bool | None] = mapped_column(Boolean)
    linkedin_growth_pct: Mapped[float | None] = mapped_column(Float)
    is_hiring: Mapped[bool | None] = mapped_column(Boolean)
    funding_amount_cr: Mapped[float | None] = mapped_column(Float)
    enriched_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class SignalsRow(Base):
    __tablename__ = "signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), unique=True, nullable=False)
    hiring: Mapped[bool] = mapped_column(Boolean, default=False)
    funding: Mapped[bool] = mapped_column(Boolean, default=False)
    expansion: Mapped[bool] = mapped_column(Boolean, default=False)
    seo_weakness: Mapped[bool] = mapped_column(Boolean, default=False)
    running_ads: Mapped[bool] = mapped_column(Boolean, default=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class ScoredLeadRow(Base):
    __tablename__ = "scored_leads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), unique=True, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[str] = mapped_column(String(10), nullable=False)
    ai_summary: Mapped[str | None] = mapped_column(Text)
    signal_details: Mapped[str | None] = mapped_column(Text)  # JSON string
    scored_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class FeedbackRow(Base):
    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    converted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    outcome: Mapped[str | None] = mapped_column(String(50))  # meeting_booked / deal_won / no_reply / rejected
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=_now)
