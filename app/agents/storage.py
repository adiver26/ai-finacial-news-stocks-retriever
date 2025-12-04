"""Storage & Indexing Agent - persists data to SQLite and FAISS."""

import numpy as np
from datetime import datetime
from app.agents.state import AgentState, ProcessedArticle
from app.models.database import SessionLocal, NewsArticle, Entity, StockImpact
from app.services.faiss_db import faiss_service
from app.services.bm25 import bm25_service


def storage_agent(state: AgentState) -> dict:
    """
    Storage & Indexing Agent - persists articles to database and index.
    
    Responsibilities:
    - Store article in SQLite
    - Store entities and stock impacts
    - Add embedding to FAISS index
    - Update BM25 index
    """
    article = state.get("current_article")
    embedding = state.get("embedding")
    entities = state.get("entities", [])
    stock_impacts = state.get("stock_impacts", [])
    is_duplicate = state.get("is_duplicate", False)
    duplicate_of_id = state.get("duplicate_of_id")
    current_index = state.get("current_index", 0)
    
    if article is None:
        return {"current_index": current_index + 1}
    
    with SessionLocal() as session:
        # Parse published_at
        try:
            published_at = datetime.fromisoformat(article["published_at"].replace("Z", "+00:00"))
        except:
            published_at = datetime.utcnow()
        
        # Create article record
        db_article = NewsArticle(
            title=article["title"],
            content=article["content"],
            source=article["source"],
            url=article.get("url"),
            published_at=published_at,
            is_duplicate=is_duplicate,
            duplicate_of_id=duplicate_of_id
        )
        session.add(db_article)
        session.flush()  # Get the ID
        
        article_id = db_article.id
        
        # Add embedding to FAISS (even for duplicates, for search)
        embedding_id = None
        if embedding:
            embedding_array = np.array(embedding, dtype=np.float32)
            embedding_id = faiss_service.add_embedding(article_id, embedding_array)
            db_article.embedding_id = embedding_id
        
        # Store entities (only for non-duplicates)
        if not is_duplicate:
            for ent in entities:
                db_entity = Entity(
                    article_id=article_id,
                    name=ent["name"],
                    entity_type=ent["entity_type"]
                )
                session.add(db_entity)
            
            # Store stock impacts
            for impact in stock_impacts:
                db_impact = StockImpact(
                    article_id=article_id,
                    symbol=impact["symbol"],
                    confidence=impact["confidence"],
                    impact_type=impact["impact_type"]
                )
                session.add(db_impact)
            
            # Update BM25 index
            bm25_service.add_document(article_id, f"{article['title']} {article['content']}")
        
        session.commit()
        
        # Create processed article record
        processed: ProcessedArticle = {
            "id": article_id,
            "title": article["title"],
            "content": article["content"],
            "source": article["source"],
            "published_at": article["published_at"],
            "url": article.get("url"),
            "is_duplicate": is_duplicate,
            "duplicate_of_id": duplicate_of_id,
            "entities": entities,
            "stock_impacts": stock_impacts,
            "embedding_id": embedding_id
        }
        
        status = "duplicate" if is_duplicate else "unique"
        print(f"Stored article {article_id}: '{article['title'][:50]}...' ({status})")
        
        return {
            "processed_articles": [processed],
            "current_index": current_index + 1
        }


def save_indices():
    """Save FAISS index to disk."""
    faiss_service.save_index()
    print("FAISS index saved to disk")
