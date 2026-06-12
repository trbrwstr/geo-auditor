from datetime import datetime
from typing import List, Dict, Optional
from pydantic import BaseModel


class AuditCreate(BaseModel):
    brand_name: str
    brand_website: Optional[str] = None
    industry: Optional[str] = None
    competitors: Optional[List[str]] = []
    keywords: Optional[List[str]] = []


class QueryResultSchema(BaseModel):
    id: int
    source: str
    query_text: str
    raw_response: str
    response_metadata: Dict
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisResultSchema(BaseModel):
    id: int
    audit_id: int
    brand_mentions: Dict
    competitor_mentions: Dict
    sentiment_scores: Dict
    visibility_scores: Dict
    recommendation_scores: Dict
    keyword_matches: Dict
    model_breakdown: Dict
    actionable_insights: List[str]
    overall_score: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True


class AuditOut(BaseModel):
    id: int
    brand_name: str
    brand_website: Optional[str]
    industry: Optional[str]
    competitors: List[str]
    keywords: List[str]
    status: str
    overall_score: Optional[float]
    created_at: datetime
    completed_at: Optional[datetime]
    report_path: Optional[str]

    class Config:
        from_attributes = True


class AuditDetailOut(AuditOut):
    queries: List[QueryResultSchema]
    analysis: Optional[AnalysisResultSchema]


class ReportUrl(BaseModel):
    url: str


class GeoScoreBreakdown(BaseModel):
    visibility: float
    sentiment: float
    recommendations: float
    authority: float
    keyword_alignment: float
    overall: float
