"""Query Processing Agent - handles user queries with context expansion."""

import time
import numpy as np
from app.agents.state import QueryState
from app.services.embeddings import embedding_service
from app.services.ner import ner_service
from app.services.faiss_db import faiss_service
from app.services.bm25 import bm25_service
from app.services.llm import llm_service
from app.models.database import SessionLocal, NewsArticle, Entity, StockImpact
from app.data.stock_mappings import COMPANY_ALIASES, SECTOR_STOCKS, REGULATORS


def query_understanding_agent(state: QueryState) -> dict:
    """
    Query Understanding Agent - parses and expands query.
    
    Responsibilities:
    - Extract entities from query
    - Generate query embedding
    - Identify query intent (company, sector, regulator, theme)
    """
    query = state.get("query", "")
    start_time = time.time()
    
    # Extract entities from query
    query_entities = ner_service.extract_query_entities(query)
    
    # Generate query embedding
    query_embedding = embedding_service.encode(query)
    if query_embedding.ndim > 1:
        query_embedding = query_embedding[0]
    
    return {
        "query_embedding": query_embedding.tolist(),
        "query_entities": query_entities,
        "processing_time_ms": (time.time() - start_time) * 1000
    }


def semantic_search_agent(state: QueryState) -> dict:
    """
    Semantic Search Agent - performs FAISS similarity search.
    
    Responsibilities:
    - Search FAISS index with query embedding
    - Expand search based on entities (company → sector expansion)
    """
    query_embedding = state.get("query_embedding")
    query_entities = state.get("query_entities", {})
    limit = state.get("limit", 10)
    start_time = time.time()
    
    if query_embedding is None:
        return {"semantic_results": []}
    
    embedding_array = np.array(query_embedding, dtype=np.float32)
    
    # Initial semantic search
    results = faiss_service.search(embedding_array, k=limit * 2)
    
    # Expand search based on entities
    expanded_ids = set()
    
    # If company is mentioned, also get sector news
    companies = query_entities.get("companies", [])
    for company in companies:
        symbol = COMPANY_ALIASES.get(company)
        if symbol:
            # Get sector for this company
            from app.data.stock_mappings import STOCK_DATABASE
            stock_info = STOCK_DATABASE.get(symbol, {})
            sector = stock_info.get("sector")
            if sector:
                # Add articles tagged with this sector
                sector_article_ids = _get_articles_by_sector(sector)
                expanded_ids.update(sector_article_ids)
    
    # If sector is mentioned, get all sector articles
    sectors = query_entities.get("sectors", [])
    for sector in sectors:
        sector_article_ids = _get_articles_by_sector(sector)
        expanded_ids.update(sector_article_ids)
    
    # If regulator is mentioned, get articles mentioning that regulator
    regulators = query_entities.get("regulators", [])
    for regulator in regulators:
        regulator_article_ids = _get_articles_by_regulator(regulator)
        expanded_ids.update(regulator_article_ids)
    
    # Combine semantic results with expanded results
    result_ids = set(r[0] for r in results)
    all_ids = result_ids | expanded_ids
    
    # Re-score expanded articles
    final_results = list(results)
    for article_id in expanded_ids - result_ids:
        # Get embedding and compute similarity
        article_embedding = faiss_service.get_embedding_by_id(article_id)
        if article_embedding is not None:
            similarity = float(np.dot(embedding_array, article_embedding))
            final_results.append((article_id, similarity))
    
    # Sort by similarity
    final_results.sort(key=lambda x: x[1], reverse=True)
    
    elapsed = (time.time() - start_time) * 1000
    current_time = state.get("processing_time_ms", 0)
    
    return {
        "semantic_results": final_results[:limit * 2],
        "processing_time_ms": current_time + elapsed
    }


def reranking_agent(state: QueryState) -> dict:
    """
    Re-ranking Agent - uses BM25 to re-rank semantic results.
    
    Responsibilities:
    - Apply BM25 scoring to semantic search results
    - Combine semantic and lexical scores
    """
    query = state.get("query", "")
    semantic_results = state.get("semantic_results", [])
    limit = state.get("limit", 10)
    start_time = time.time()
    
    if not semantic_results:
        return {"reranked_results": []}
    
    # Get article texts for BM25
    article_ids = [r[0] for r in semantic_results]
    semantic_scores = [r[1] for r in semantic_results]
    
    with SessionLocal() as session:
        articles = session.query(NewsArticle).filter(
            NewsArticle.id.in_(article_ids)
        ).all()
        
        id_to_article = {a.id: a for a in articles}
        
        # Maintain order
        ordered_texts = []
        ordered_ids = []
        ordered_semantic_scores = []
        
        for aid, score in semantic_results:
            if aid in id_to_article:
                article = id_to_article[aid]
                ordered_texts.append(f"{article.title} {article.content}")
                ordered_ids.append(aid)
                ordered_semantic_scores.append(score)
    
    if not ordered_texts:
        return {"reranked_results": semantic_results[:limit]}
    
    # Apply BM25 re-ranking
    reranked = bm25_service.rerank(
        query=query,
        candidate_ids=ordered_ids,
        candidate_texts=ordered_texts,
        semantic_scores=ordered_semantic_scores,
        alpha=0.6  # Weight towards semantic
    )
    
    elapsed = (time.time() - start_time) * 1000
    current_time = state.get("processing_time_ms", 0)
    
    return {
        "reranked_results": reranked[:limit],
        "processing_time_ms": current_time + elapsed
    }


async def response_generation_agent(state: QueryState) -> dict:
    """
    Response Generation Agent - generates final response with LLM.
    
    Responsibilities:
    - Fetch full article details
    - Generate natural language response using Gemini
    """
    query = state.get("query", "")
    reranked_results = state.get("reranked_results", [])
    query_entities = state.get("query_entities", {})
    include_context = state.get("include_context", True)
    start_time = time.time()
    
    if not reranked_results:
        return {
            "relevant_articles": [],
            "answer": f"No relevant news found for your query: '{query}'",
            "processing_time_ms": state.get("processing_time_ms", 0)
        }
    
    # Fetch full article details
    article_ids = [r[0] for r in reranked_results]
    
    with SessionLocal() as session:
        articles = session.query(NewsArticle).filter(
            NewsArticle.id.in_(article_ids),
            NewsArticle.is_duplicate == False
        ).all()
        
        # Get entities and impacts for each article
        relevant_articles = []
        for article in articles:
            entities = session.query(Entity).filter(
                Entity.article_id == article.id
            ).all()
            
            impacts = session.query(StockImpact).filter(
                StockImpact.article_id == article.id
            ).all()
            
            relevant_articles.append({
                "id": article.id,
                "title": article.title,
                "content": article.content,
                "source": article.source,
                "published_at": article.published_at.isoformat() if article.published_at else None,
                "url": article.url,
                "entities": [{"name": e.name, "entity_type": e.entity_type} for e in entities],
                "stock_impacts": [
                    {"symbol": i.symbol, "confidence": i.confidence, "impact_type": i.impact_type}
                    for i in impacts
                ]
            })
    
    # Sort by relevance score
    id_to_score = {r[0]: r[1] for r in reranked_results}
    relevant_articles.sort(key=lambda x: id_to_score.get(x["id"], 0), reverse=True)
    
    # Generate response
    if include_context:
        answer = await llm_service.generate_response(query, relevant_articles, query_entities)
    else:
        answer = f"Found {len(relevant_articles)} relevant article(s)."
    
    elapsed = (time.time() - start_time) * 1000
    current_time = state.get("processing_time_ms", 0)
    
    return {
        "relevant_articles": relevant_articles,
        "answer": answer,
        "processing_time_ms": current_time + elapsed
    }


def _get_articles_by_sector(sector: str) -> set[int]:
    """Get article IDs that mention a sector."""
    with SessionLocal() as session:
        entities = session.query(Entity).filter(
            Entity.entity_type == "SECTOR",
            Entity.name == sector
        ).all()
        return {e.article_id for e in entities}


def _get_articles_by_regulator(regulator: str) -> set[int]:
    """Get article IDs that mention a regulator."""
    with SessionLocal() as session:
        entities = session.query(Entity).filter(
            Entity.entity_type == "REGULATOR",
            Entity.name == regulator
        ).all()
        return {e.article_id for e in entities}
