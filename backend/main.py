import os
from datetime import datetime
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database import init_db, get_db
from backend.models import Audit, QueryResult, AnalysisResult
from backend.schemas import (
    AuditCreate, AuditOut, AuditDetailOut, ReportUrl, GeoScoreBreakdown
)
from backend.llm_engines import LLMOrchestrator
from backend.scrapers import run_scrapers
from backend.analysis_engine import GeoAnalyzer
from backend.report_generator import ReportGenerator
from backend.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="GEO Auditor", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/audits", response_model=AuditOut)
async def create_audit(data: AuditCreate, db: AsyncSession = Depends(get_db)):
    audit = Audit(
        brand_name=data.brand_name,
        brand_website=data.brand_website,
        industry=data.industry,
        competitors=data.competitors or [],
        keywords=data.keywords or [],
        status="pending",
    )
    db.add(audit)
    await db.commit()
    await db.refresh(audit)
    return audit


@app.post("/api/audits/{audit_id}/run")
async def run_audit(audit_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Audit).where(Audit.id == audit_id))
    audit = result.scalar_one_or_none()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")

    audit.status = "running"
    await db.commit()

    orchestrator = LLMOrchestrator()
    llm_results = await orchestrator.run_audit(
        brand=audit.brand_name,
        industry=audit.industry or "",
        competitors=audit.competitors or [],
        keywords=audit.keywords or [],
    )

    # Store LLM results
    for res in llm_results:
        qr = QueryResult(
            audit_id=audit.id,
            source=res["source"],
            query_text=res["query_text"],
            raw_response=res["raw_response"],
            response_metadata=res.get("response_metadata", {}),
        )
        db.add(qr)

    # Run scrapers on a sample query
    scraper_results = await run_scrapers(
        f"What is {audit.brand_name} and how does it compare to alternatives?"
    )
    for res in scraper_results:
        qr = QueryResult(
            audit_id=audit.id,
            source=res["source"],
            query_text=res["query_text"],
            raw_response=res["raw_response"],
            response_metadata=res.get("response_metadata", {}),
        )
        db.add(qr)

    await db.commit()

    # Analyze from in-memory results (avoid lazy-loading after commit)
    all_responses = [{"source": r["source"], "raw_response": r["raw_response"]} for r in llm_results]
    all_responses.extend([{"source": r["source"], "raw_response": r["raw_response"]} for r in scraper_results])

    analyzer = GeoAnalyzer(
        brand=audit.brand_name,
        competitors=audit.competitors or [],
        keywords=audit.keywords or [],
    )
    analysis = analyzer.analyze_responses(all_responses)

    analysis_obj = AnalysisResult(
        audit_id=audit.id,
        brand_mentions=analysis["brand_mentions"],
        competitor_mentions=analysis["competitor_mentions"],
        sentiment_scores=analysis["sentiment_scores"],
        visibility_scores=analysis["visibility_scores"],
        recommendation_scores=analysis["recommendation_scores"],
        keyword_matches=analysis["keyword_matches"],
        model_breakdown=analysis["model_breakdown"],
        actionable_insights=analysis["actionable_insights"],
        overall_score=analysis["overall_score"],
    )
    db.add(analysis_obj)

    audit.status = "completed"
    audit.overall_score = analysis["overall_score"]
    audit.completed_at = datetime.utcnow()
    await db.commit()
    await db.refresh(audit)

    return {"status": "completed", "audit_id": audit.id, "overall_score": audit.overall_score}


@app.get("/api/audits", response_model=List[AuditOut])
async def list_audits(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Audit).order_by(Audit.created_at.desc()))
    return result.scalars().all()


@app.get("/api/audits/{audit_id}", response_model=AuditDetailOut)
async def get_audit(audit_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Audit)
        .options(selectinload(Audit.queries), selectinload(Audit.analysis))
        .where(Audit.id == audit_id)
    )
    audit = result.scalar_one_or_none()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    return audit


@app.get("/api/audits/{audit_id}/breakdown")
async def get_breakdown(audit_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Audit).options(selectinload(Audit.analysis)).where(Audit.id == audit_id)
    )
    audit = result.scalar_one_or_none()
    if not audit or not audit.analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    a = audit.analysis
    brand_total = sum(a.brand_mentions.values()) if a.brand_mentions else 0
    comp_total = sum(a.competitor_mentions.values()) if a.competitor_mentions else 0
    sent_avg = (sum(a.sentiment_scores.values()) / max(len(a.sentiment_scores), 1)) if a.sentiment_scores else 0
    vis_avg = (sum(a.visibility_scores.values()) / max(len(a.visibility_scores), 1)) if a.visibility_scores else 0
    rec_avg = (sum(a.recommendation_scores.values()) / max(len(a.recommendation_scores), 1)) if a.recommendation_scores else 0
    kw_count = len(a.keyword_matches) if a.keyword_matches else 0

    return GeoScoreBreakdown(
        visibility=min(vis_avg * 25, 25),
        sentiment=min((sent_avg + 1) * 12.5, 25),
        recommendations=min(rec_avg * 25, 25),
        authority=max(0, 25 - min(comp_total * 2, 25)),
        keyword_alignment=min(kw_count * 5, 25),
        overall=a.overall_score or 0,
    )


@app.post("/api/audits/{audit_id}/report")
async def generate_report(audit_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Audit).options(selectinload(Audit.analysis)).where(Audit.id == audit_id)
    )
    audit = result.scalar_one_or_none()
    if not audit or not audit.analysis:
        raise HTTPException(status_code=404, detail="Audit or analysis not found")

    a = audit.analysis
    sources = list(a.brand_mentions.keys()) if a.brand_mentions else []

    source_data = {}
    for src in sources:
        source_data[src] = {
            "mentions": a.brand_mentions.get(src, 0),
            "sentiment": a.sentiment_scores.get(src, 0),
            "visibility": a.visibility_scores.get(src, 0),
            "recommended": a.recommendation_scores.get(src, 0) > 0.3,
        }

    audit_data = {
        "brand_name": audit.brand_name,
        "industry": audit.industry,
        "overall_score": a.overall_score,
        "query_count": len(audit.queries),
        "sources": sources,
        "competitors": audit.competitors,
        "keywords": audit.keywords,
        "source_data": source_data,
        "competitor_data": a.competitor_mentions or {},
        "keyword_data": a.keyword_matches or {},
        "insights": a.actionable_insights or [],
        "breakdown": {
            "visibility": min((sum(a.visibility_scores.values()) / max(len(a.visibility_scores), 1)) * 25, 25) if a.visibility_scores else 0,
            "sentiment": min((sum(a.sentiment_scores.values()) / max(len(a.sentiment_scores), 1) + 1) * 12.5, 25) if a.sentiment_scores else 0,
            "recommendations": min((sum(a.recommendation_scores.values()) / max(len(a.recommendation_scores), 1)) * 25, 25) if a.recommendation_scores else 0,
            "authority": max(0, 25 - min(sum(a.competitor_mentions.values()) * 2, 25)) if a.competitor_mentions else 0,
            "keyword_alignment": min(len(a.keyword_matches) * 5, 25) if a.keyword_matches else 0,
        },
    }

    gen = ReportGenerator()
    path = os.path.join(settings.reports_dir, f"audit_{audit_id}.pdf")
    gen.generate_pdf(audit_data, path)

    audit.report_path = path
    await db.commit()

    return ReportUrl(url=f"/api/reports/audit_{audit_id}.pdf")


@app.get("/api/reports/{filename}")
async def download_report(filename: str):
    path = os.path.join(settings.reports_dir, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Report not found")
    from fastapi.responses import FileResponse
    return FileResponse(path, media_type="application/pdf", filename=filename)


@app.delete("/api/audits/{audit_id}")
async def delete_audit(audit_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Audit).where(Audit.id == audit_id))
    audit = result.scalar_one_or_none()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    await db.delete(audit)
    await db.commit()
    return {"deleted": True}

_frontend_dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(_frontend_dist):
    app.mount("/", StaticFiles(directory=_frontend_dist, html=True), name="static")
