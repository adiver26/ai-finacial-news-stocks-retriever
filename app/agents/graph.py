"""LangGraph workflow definitions for news processing and query handling."""

from typing import Literal
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState, QueryState
from app.agents.ingestion import ingestion_agent
from app.agents.deduplication import deduplication_agent
from app.agents.entity_extraction import entity_extraction_agent
from app.agents.stock_impact import stock_impact_agent
from app.agents.storage import storage_agent, save_indices
from app.agents.query_processor import (
    query_understanding_agent,
    semantic_search_agent,
    reranking_agent,
    response_generation_agent
)


def should_continue_processing(state: AgentState) -> Literal["ingestion", "end"]:
    """Determine if there are more articles to process."""
    raw_articles = state.get("raw_articles", [])
    current_index = state.get("current_index", 0)
    
    if current_index < len(raw_articles):
        return "ingestion"
    return "end"


def should_skip_duplicate(state: AgentState) -> Literal["entity_extraction", "storage"]:
    """Skip entity extraction and impact analysis for duplicates."""
    if state.get("is_duplicate", False):
        return "storage"
    return "entity_extraction"


def build_news_processing_graph() -> StateGraph:
    """
    Build the LangGraph for news article processing.
    
    Flow:
    ingestion → deduplication → [entity_extraction → stock_impact] → storage → (loop)
    
    For duplicates, skips entity_extraction and stock_impact.
    """
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("ingestion", ingestion_agent)
    workflow.add_node("deduplication", deduplication_agent)
    workflow.add_node("entity_extraction", entity_extraction_agent)
    workflow.add_node("stock_impact", stock_impact_agent)
    workflow.add_node("storage", storage_agent)
    
    # Set entry point
    workflow.set_entry_point("ingestion")
    
    # Add edges
    workflow.add_edge("ingestion", "deduplication")
    workflow.add_conditional_edges(
        "deduplication",
        should_skip_duplicate,
        {
            "entity_extraction": "entity_extraction",
            "storage": "storage"
        }
    )
    workflow.add_edge("entity_extraction", "stock_impact")
    workflow.add_edge("stock_impact", "storage")
    workflow.add_conditional_edges(
        "storage",
        should_continue_processing,
        {
            "ingestion": "ingestion",
            "end": END
        }
    )
    
    return workflow.compile()


def build_query_processing_graph() -> StateGraph:
    """
    Build the LangGraph for query processing.
    
    Flow:
    query_understanding → semantic_search → reranking → response_generation
    """
    workflow = StateGraph(QueryState)
    
    # Add nodes
    workflow.add_node("query_understanding", query_understanding_agent)
    workflow.add_node("semantic_search", semantic_search_agent)
    workflow.add_node("reranking", reranking_agent)
    workflow.add_node("response_generation", response_generation_agent)
    
    # Set entry point
    workflow.set_entry_point("query_understanding")
    
    # Add edges (linear flow)
    workflow.add_edge("query_understanding", "semantic_search")
    workflow.add_edge("semantic_search", "reranking")
    workflow.add_edge("reranking", "response_generation")
    workflow.add_edge("response_generation", END)
    
    return workflow.compile()


# Compiled graphs
news_processing_graph = None
query_processing_graph = None


def get_news_processing_graph():
    """Get or create the news processing graph."""
    global news_processing_graph
    if news_processing_graph is None:
        news_processing_graph = build_news_processing_graph()
    return news_processing_graph


def get_query_processing_graph():
    """Get or create the query processing graph."""
    global query_processing_graph
    if query_processing_graph is None:
        query_processing_graph = build_query_processing_graph()
    return query_processing_graph


async def process_articles(articles: list[dict]) -> list[dict]:
    """
    Process a batch of articles through the news processing pipeline.
    
    Args:
        articles: List of raw article dictionaries
    
    Returns:
        List of processed article results
    """
    from datetime import datetime
    
    graph = get_news_processing_graph()
    
    initial_state: AgentState = {
        "raw_articles": articles,
        "current_article": None,
        "current_index": 0,
        "is_duplicate": False,
        "duplicate_of_id": None,
        "similarity_score": 0.0,
        "embedding": None,
        "entities": [],
        "stock_impacts": [],
        "processed_articles": [],
        "errors": [],
        "processing_start_time": datetime.utcnow().isoformat(),
        "processing_end_time": None
    }
    
    # Run the graph
    result = graph.invoke(initial_state)
    
    # Save indices after processing
    save_indices()
    
    return result.get("processed_articles", [])


async def process_query(
    query: str,
    limit: int = 10,
    include_context: bool = True
) -> dict:
    """
    Process a user query through the query pipeline.
    
    Args:
        query: User's natural language query
        limit: Maximum number of results
        include_context: Whether to include LLM-generated response
    
    Returns:
        Query response with articles and answer
    """
    from app.data.stock_mappings import STOCK_DATABASE
    
    graph = get_query_processing_graph()
    
    initial_state: QueryState = {
        "query": query,
        "limit": limit,
        "include_context": include_context,
        "query_embedding": None,
        "query_entities": {},
        "semantic_results": [],
        "reranked_results": [],
        "relevant_articles": [],
        "answer": "",
        "processing_time_ms": 0.0
    }
    
    # Run the graph (async for response generation)
    result = await graph.ainvoke(initial_state)
    
    # Aggregate stock impacts across all articles
    stock_aggregation = {}
    for article in result.get("relevant_articles", []):
        for impact in article.get("stock_impacts", []):
            symbol = impact["symbol"]
            if symbol not in stock_aggregation:
                stock_info = STOCK_DATABASE.get(symbol, {})
                stock_aggregation[symbol] = {
                    "symbol": symbol,
                    "name": stock_info.get("name", symbol),
                    "sector": stock_info.get("sector", "Unknown"),
                    "total_mentions": 0,
                    "confidence_sum": 0.0,
                    "impact_types": set()
                }
            stock_aggregation[symbol]["total_mentions"] += 1
            stock_aggregation[symbol]["confidence_sum"] += impact["confidence"]
            stock_aggregation[symbol]["impact_types"].add(impact["impact_type"])
    
    # Convert to list with averaged confidence
    impacted_stocks = []
    for symbol, data in stock_aggregation.items():
        impacted_stocks.append({
            "symbol": data["symbol"],
            "name": data["name"],
            "sector": data["sector"],
            "total_mentions": data["total_mentions"],
            "avg_confidence": round(data["confidence_sum"] / data["total_mentions"], 3),
            "impact_types": list(data["impact_types"])
        })
    
    # Sort by total mentions (descending), then by avg confidence
    impacted_stocks.sort(key=lambda x: (-x["total_mentions"], -x["avg_confidence"]))
    
    return {
        "query": query,
        "answer": result.get("answer", ""),
        "relevant_articles": result.get("relevant_articles", []),
        "impacted_stocks": impacted_stocks,
        "entities_found": list(result.get("query_entities", {}).get("companies", [])) +
                         list(result.get("query_entities", {}).get("sectors", [])) +
                         list(result.get("query_entities", {}).get("regulators", [])),
        "processing_time_ms": result.get("processing_time_ms", 0.0)
    }
