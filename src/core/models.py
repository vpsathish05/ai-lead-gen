from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel


class LeadCategory(str, Enum):
    HOT = "hot"
    WARM = "warm"
    COLD = "cold"


class Company(BaseModel):
    id: Optional[str] = None
    name: str
    website: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    employee_count: Optional[int] = None
    revenue_cr: Optional[float] = None
    source: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    # source-level signals (populated by discover stage)
    rating: Optional[float] = None
    reviews: Optional[int] = None


class EnrichedCompany(Company):
    seo_score: Optional[int] = None
    mobile_friendly: Optional[bool] = None
    linkedin_growth_pct: Optional[float] = None
    social_followers: Optional[int] = None
    is_hiring: Optional[bool] = None
    is_expanding: Optional[bool] = None
    funding_amount_cr: Optional[float] = None
    has_meta_pixel: Optional[bool] = None


class Signals(BaseModel):
    hiring: bool = False
    funding: bool = False
    expansion: bool = False
    seo_weakness: bool = False
    running_ads: bool = False


class SignalEvidence(BaseModel):
    signal: str
    triggered: bool
    score_contribution: int
    evidence: str
    source_url: Optional[str] = None


class ScoredLead(BaseModel):
    company: EnrichedCompany
    signals: Signals
    score: int
    category: LeadCategory
    ai_summary: Optional[str] = None
    signal_details: list[SignalEvidence] = []
    scored_at: datetime = datetime.utcnow()



from typing import Generic, TypeVar

T = TypeVar("T")


class StageResult(BaseModel, Generic[T]):
    ok: bool
    data: T | None = None
    error: str | None = None

    @classmethod
    def success(cls, data: T) -> "StageResult[T]":
        return cls(ok=True, data=data)

    @classmethod
    def failure(cls, error: Exception) -> "StageResult[T]":
        return cls(ok=False, error=str(error))
