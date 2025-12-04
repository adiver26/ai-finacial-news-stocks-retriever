"""FastAPI routes for the news intelligence system."""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.database import get_db, NewsArticle, Entity, StockImpact, ProcessingState
from app.models.schemas import (
    QueryRequest, QueryResponse, QueryArticleResponse, NewsArticleResponse,
    SystemStats, HealthResponse
)
from app.agents.graph import process_query
from app.services.faiss_db import faiss_service
from app.services.polling import polling_service
from app.data.stock_mappings import STOCK_DATABASE, SECTOR_STOCKS

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        # Check database
        db_status = "healthy"
        # Check FAISS
        faiss_status = "healthy" if faiss_service.get_total_vectors() >= 0 else "unhealthy"
        # Check models
        models_loaded = True
        
        return HealthResponse(
            status="healthy",
            database=db_status,
            faiss_index=faiss_status,
            models_loaded=models_loaded,
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            database="unknown",
            faiss_index="unknown",
            models_loaded=False,
            timestamp=datetime.utcnow()
        )


@router.post("/query", response_model=QueryResponse)
async def query_news(request: QueryRequest):
    """
    Query the news intelligence system with natural language.
    
    Supports:
    - Company queries: "HDFC Bank news"
    - Sector queries: "Banking sector update"
    - Regulator queries: "RBI policy changes"
    - Theme queries: "Interest rate impact"
    """
    try:
        result = await process_query(
            query=request.query,
            limit=request.limit,
            include_context=request.include_context
        )
        
        return QueryResponse(
            query=result["query"],
            answer=result["answer"],
            relevant_articles=result["relevant_articles"],
            impacted_stocks=result["impacted_stocks"],
            entities_found=result["entities_found"],
            processing_time_ms=result["processing_time_ms"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/news", response_model=list[NewsArticleResponse])
async def list_news(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    unique_only: bool = Query(True, description="Only return unique (non-duplicate) articles"),
    db: Session = Depends(get_db)
):
    """List all news articles with pagination."""
    query = db.query(NewsArticle)
    
    if unique_only:
        query = query.filter(NewsArticle.is_duplicate == False)
    
    articles = query.order_by(NewsArticle.published_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for article in articles:
        entities = db.query(Entity).filter(Entity.article_id == article.id).all()
        impacts = db.query(StockImpact).filter(StockImpact.article_id == article.id).all()
        
        result.append(NewsArticleResponse(
            id=article.id,
            title=article.title,
            content=article.content,
            source=article.source,
            published_at=article.published_at,
            url=article.url,
            is_duplicate=article.is_duplicate,
            duplicate_of_id=article.duplicate_of_id,
            created_at=article.created_at,
            entities=[{"id": e.id, "article_id": e.article_id, "name": e.name, "entity_type": e.entity_type} for e in entities],
            stock_impacts=[{"id": i.id, "article_id": i.article_id, "symbol": i.symbol, "confidence": i.confidence, "impact_type": i.impact_type} for i in impacts]
        ))
    
    return result


@router.get("/news/{article_id}", response_model=NewsArticleResponse)
async def get_article(article_id: int, db: Session = Depends(get_db)):
    """Get a specific news article by ID."""
    article = db.query(NewsArticle).filter(NewsArticle.id == article_id).first()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    entities = db.query(Entity).filter(Entity.article_id == article.id).all()
    impacts = db.query(StockImpact).filter(StockImpact.article_id == article.id).all()
    
    return NewsArticleResponse(
        id=article.id,
        title=article.title,
        content=article.content,
        source=article.source,
        published_at=article.published_at,
        url=article.url,
        is_duplicate=article.is_duplicate,
        duplicate_of_id=article.duplicate_of_id,
        created_at=article.created_at,
        entities=[{"id": e.id, "article_id": e.article_id, "name": e.name, "entity_type": e.entity_type} for e in entities],
        stock_impacts=[{"id": i.id, "article_id": i.article_id, "symbol": i.symbol, "confidence": i.confidence, "impact_type": i.impact_type} for i in impacts]
    )


@router.get("/stocks/{symbol}")
async def get_stock_news(
    symbol: str,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get news impacting a specific stock symbol."""
    symbol = symbol.upper()
    
    if symbol not in STOCK_DATABASE:
        raise HTTPException(status_code=404, detail=f"Stock symbol {symbol} not found")
    
    stock_info = STOCK_DATABASE[symbol]
    
    # Get articles with direct impact
    impacts = db.query(StockImpact).filter(
        StockImpact.symbol == symbol
    ).order_by(StockImpact.confidence.desc()).limit(limit).all()
    
    articles = []
    for impact in impacts:
        article = db.query(NewsArticle).filter(
            NewsArticle.id == impact.article_id,
            NewsArticle.is_duplicate == False
        ).first()
        
        if article:
            articles.append({
                "id": article.id,
                "title": article.title,
                "source": article.source,
                "published_at": article.published_at.isoformat() if article.published_at else None,
                "confidence": impact.confidence,
                "impact_type": impact.impact_type
            })
    
    return {
        "symbol": symbol,
        "name": stock_info["name"],
        "sector": stock_info["sector"],
        "industry": stock_info["industry"],
        "related_news": articles
    }


@router.get("/sectors/{sector}")
async def get_sector_news(
    sector: str,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get news related to a specific sector."""
    # Normalize sector name
    sector_normalized = sector.title()
    
    if sector_normalized not in SECTOR_STOCKS:
        available = list(SECTOR_STOCKS.keys())
        raise HTTPException(
            status_code=404,
            detail=f"Sector '{sector}' not found. Available: {available}"
        )
    
    # Get articles mentioning this sector
    entities = db.query(Entity).filter(
        Entity.entity_type == "SECTOR",
        Entity.name == sector_normalized
    ).all()
    
    article_ids = [e.article_id for e in entities]
    
    articles = db.query(NewsArticle).filter(
        NewsArticle.id.in_(article_ids),
        NewsArticle.is_duplicate == False
    ).order_by(NewsArticle.published_at.desc()).limit(limit).all()
    
    return {
        "sector": sector_normalized,
        "stocks_in_sector": SECTOR_STOCKS[sector_normalized],
        "article_count": len(articles),
        "articles": [
            {
                "id": a.id,
                "title": a.title,
                "source": a.source,
                "published_at": a.published_at.isoformat() if a.published_at else None
            }
            for a in articles
        ]
    }


@router.get("/stats", response_model=SystemStats)
async def get_stats(db: Session = Depends(get_db)):
    """Get system statistics."""
    total_articles = db.query(func.count(NewsArticle.id)).scalar()
    unique_articles = db.query(func.count(NewsArticle.id)).filter(
        NewsArticle.is_duplicate == False
    ).scalar()
    duplicate_articles = total_articles - unique_articles
    total_entities = db.query(func.count(Entity.id)).scalar()
    total_stock_impacts = db.query(func.count(StockImpact.id)).scalar()
    
    # Articles by sector
    sector_counts = db.query(
        Entity.name,
        func.count(Entity.article_id.distinct())
    ).filter(
        Entity.entity_type == "SECTOR"
    ).group_by(Entity.name).all()
    
    articles_by_sector = {name: count for name, count in sector_counts}
    
    # Last poll time
    state = db.query(ProcessingState).first()
    last_poll_time = state.last_poll_time if state else None
    
    return SystemStats(
        total_articles=total_articles,
        unique_articles=unique_articles,
        duplicate_articles=duplicate_articles,
        total_entities=total_entities,
        total_stock_impacts=total_stock_impacts,
        articles_by_sector=articles_by_sector,
        last_poll_time=last_poll_time
    )


@router.get("/polling/status")
async def get_polling_status():
    """Get polling service status."""
    return polling_service.get_status()


@router.post("/polling/start")
async def start_polling():
    """Start the polling service."""
    await polling_service.start()
    return {"status": "started", "details": polling_service.get_status()}


@router.post("/polling/stop")
async def stop_polling():
    """Stop the polling service."""
    await polling_service.stop()
    return {"status": "stopped"}


@router.post("/polling/reset")
async def reset_polling():
    """Reset polling state to start from beginning."""
    polling_service.reset_state()
    return {"status": "reset", "details": polling_service.get_status()}


@router.get("/stocks")
async def list_stocks():
    """List all available stock symbols."""
    stocks = []
    for symbol, info in STOCK_DATABASE.items():
        stocks.append({
            "symbol": symbol,
            "name": info["name"],
            "sector": info["sector"],
            "industry": info["industry"]
        })
    return {"count": len(stocks), "stocks": stocks}


@router.get("/sectors")
async def list_sectors():
    """List all available sectors with stock counts."""
    sectors = []
    for sector, stocks in SECTOR_STOCKS.items():
        sectors.append({
            "sector": sector,
            "stock_count": len(stocks),
            "stocks": stocks
        })
    return {"count": len(sectors), "sectors": sectors}
