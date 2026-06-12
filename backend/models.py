from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base


class Audit(Base):
    __tablename__ = "audits"

    id = Column(Integer, primary_key=True, index=True)
    brand_name = Column(String, index=True, nullable=False)
    brand_website = Column(String, nullable=True)
    industry = Column(String, nullable=True)
    competitors = Column(JSON, default=list)
    keywords = Column(JSON, default=list)
    status = Column(String, default="pending")
    overall_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    report_path = Column(String, nullable=True)

    queries = relationship("QueryResult", back_populates="audit", cascade="all, delete-orphan")
    analysis = relationship("AnalysisResult", back_populates="audit", uselist=False, cascade="all, delete-orphan")


class QueryResult(Base):
    __tablename__ = "query_results"

    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(Integer, ForeignKey("audits.id", ondelete="CASCADE"), nullable=False)
    source = Column(String, nullable=False)
    query_text = Column(Text, nullable=False)
    raw_response = Column(Text, nullable=False)
    response_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    audit = relationship("Audit", back_populates="queries")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(Integer, ForeignKey("audits.id", ondelete="CASCADE"), nullable=False, unique=True)
    brand_mentions = Column(JSON, default=dict)
    competitor_mentions = Column(JSON, default=dict)
    sentiment_scores = Column(JSON, default=dict)
    visibility_scores = Column(JSON, default=dict)
    recommendation_scores = Column(JSON, default=dict)
    keyword_matches = Column(JSON, default=dict)
    model_breakdown = Column(JSON, default=dict)
    actionable_insights = Column(JSON, default=list)
    overall_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    audit = relationship("Audit", back_populates="analysis")
