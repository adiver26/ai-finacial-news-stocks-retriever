"""Pydantic schemas for the application."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class NewsArticleBase(BaseModel):
    """Base schema for news article."""
    title: str
    content: str
    source: str
    published_at: datetime
    url: Optional[str] = None


class NewsArticleCreate(NewsArticleBase):
    """Schema for creating a news article."""
    pass


class NewsArticleResponse(NewsArticleBase):
    """Schema for news article response."""
    id: int
    is_duplicate: bool = False
    duplicate_of_id: Optional[int] = None
    created_at: datetime
    entities: list["EntityResponse"] = []
    stock_impacts: list["StockImpactResponse"] = []
    
    class Config:
        from_attributes = True


class EntityBase(BaseModel):
    """Base schema for entity."""
    name: str
    entity_type: str  # COMPANY, SECTOR, REGULATOR, PERSON, EVENT
    

class EntityResponse(EntityBase):
    """Schema for entity response."""
    id: int
    article_id: int
    
    class Config:
        from_attributes = True


class StockImpactBase(BaseModel):
    """Base schema for stock impact."""
    symbol: str
    confidence: float = Field(ge=0.0, le=1.0)
    impact_type: str  # direct, sector, regulatory


class StockImpactResponse(StockImpactBase):
    """Schema for stock impact response."""
    id: int
    article_id: int
    
    class Config:
        from_attributes = True


# Simplified schemas for query responses
class QueryStockImpact(BaseModel):
    """Stock impact in query response."""
    symbol: str
    confidence: float
    impact_type: str


class QueryEntity(BaseModel):
    """Entity in query response."""
    name: str
    entity_type: str


class AggregatedStockImpact(BaseModel):
    """Aggregated stock impact across all articles in query response."""
    symbol: str
    name: str
    sector: str
    total_mentions: int
    avg_confidence: float
    impact_types: list[str]


class QueryArticleResponse(BaseModel):
    """Article response for query results - includes stock impacts."""
    id: int
    title: str
    content: str
    source: str
    published_at: Optional[str] = None
    url: Optional[str] = None
    entities: list[QueryEntity] = []
    stock_impacts: list[QueryStockImpact] = []


class QueryRequest(BaseModel):
    """Schema for query request."""
    query: str
    limit: int = Field(default=10, ge=1, le=100)
    include_context: bool = True


class QueryResponse(BaseModel):
    """Schema for query response."""
    query: str
    answer: str
    relevant_articles: list[QueryArticleResponse]
    impacted_stocks: list[AggregatedStockImpact] = []
    entities_found: list[str]
    processing_time_ms: float


class StockInfo(BaseModel):
    """Schema for stock information."""
    symbol: str
    name: str
    sector: str
    industry: str


class SystemStats(BaseModel):
    """Schema for system statistics."""
    total_articles: int
    unique_articles: int
    duplicate_articles: int
    total_entities: int
    total_stock_impacts: int
    articles_by_sector: dict[str, int]
    last_poll_time: Optional[datetime] = None


class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str
    database: str
    faiss_index: str
    models_loaded: bool
    timestamp: datetime
