"""News Ingestion Agent - validates and prepares incoming articles."""

from datetime import datetime
from app.agents.state import AgentState, NewsItem


def ingestion_agent(state: AgentState) -> dict:
    """
    News Ingestion Agent - validates and prepares articles for processing.
    
    Responsibilities:
    - Validate article structure
    - Normalize date formats
    - Set up processing pipeline
    """
    raw_articles = state.get("raw_articles", [])
    current_index = state.get("current_index", 0)
    
    if current_index >= len(raw_articles):
        # All articles processed
        return {
            "current_article": None,
            "processing_end_time": datetime.utcnow().isoformat()
        }
    
    article = raw_articles[current_index]
    
    # Validate required fields
    errors = state.get("errors", [])
    
    required_fields = ["title", "content", "source", "published_at"]
    missing_fields = [f for f in required_fields if not article.get(f)]
    
    if missing_fields:
        errors.append(f"Article {current_index}: missing fields {missing_fields}")
        return {
            "current_article": None,
            "current_index": current_index + 1,
            "errors": errors
        }
    
    # Normalize the article
    normalized_article: NewsItem = {
        "id": article.get("id", current_index + 1),
        "title": article["title"].strip(),
        "content": article["content"].strip(),
        "source": article["source"].strip(),
        "published_at": article["published_at"],
        "url": article.get("url")
    }
    
    return {
        "current_article": normalized_article,
        "current_index": current_index,
        "is_duplicate": False,
        "duplicate_of_id": None,
        "similarity_score": 0.0,
        "embedding": None,
        "entities": [],
        "stock_impacts": []
    }
