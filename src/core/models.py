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


class EnrichedCompany(Company):
    seo_score: Optional[int] = None
    mobile_friendly: Optional[bool] = None
    linkedin_growth_pct: Optional[float] = None
    social_followers: Optional[int] = None
    is_hiring: Optional[bool] = None
    funding_amount_cr: Optional[float] = None
    has_meta_pixel: Optional[bool] = None


class Signals(BaseModel):
    hiring: bool = False
    funding: bool = False
    expansion: bool = False
    seo_weakness: bool = False
    running_ads: bool = False


class ScoredLead(BaseModel):
    company: EnrichedCompany
    signals: Signals
    score: int
    category: LeadCategory
    ai_summary: Optional[str] = None
    scored_at: datetime = datetime.utcnow()
