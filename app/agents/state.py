"""LangGraph state definition for the multi-agent system."""

from typing import TypedDict, Optional, Annotated
from datetime import datetime
import operator


class NewsItem(TypedDict):
    """Single news article."""
    id: int
    title: str
    content: str
    source: str
    published_at: str
    url: Optional[str]


class ExtractedEntityDict(TypedDict):
    """Extracted entity."""
    name: str
    entity_type: str


class StockImpactDict(TypedDict):
    """Stock impact."""
    symbol: str
    confidence: float
    impact_type: str


class ProcessedArticle(TypedDict):
    """Fully processed article."""
    id: int
    title: str
    content: str
    source: str
    published_at: str
    url: Optional[str]
    is_duplicate: bool
    duplicate_of_id: Optional[int]
    entities: list[ExtractedEntityDict]
    stock_impacts: list[StockImpactDict]
    embedding_id: Optional[int]


class AgentState(TypedDict):
    """State passed between agents in the graph."""
    # Input
    raw_articles: list[NewsItem]
    
    # Processing state
    current_article: Optional[NewsItem]
    current_index: int
    
    # Intermediate results
    is_duplicate: bool
    duplicate_of_id: Optional[int]
    similarity_score: float
    embedding: Optional[list[float]]
    entities: list[ExtractedEntityDict]
    stock_impacts: list[StockImpactDict]
    
    # Output
    processed_articles: Annotated[list[ProcessedArticle], operator.add]
    
    # Metadata
    errors: list[str]
    processing_start_time: Optional[str]
    processing_end_time: Optional[str]


class QueryState(TypedDict):
    """State for query processing."""
    # Input
    query: str
    limit: int
    include_context: bool
    
    # Processing
    query_embedding: Optional[list[float]]
    query_entities: dict
    
    # Search results
    semantic_results: list[tuple[int, float]]
    reranked_results: list[tuple[int, float]]
    
    # Output
    relevant_articles: list[dict]
    answer: str
    processing_time_ms: float
