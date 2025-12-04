"""Deduplication Agent - identifies duplicate articles using embeddings."""

import numpy as np
from app.agents.state import AgentState
from app.services.embeddings import embedding_service
from app.services.faiss_db import faiss_service
from app.config import settings


def deduplication_agent(state: AgentState) -> dict:
    """
    Deduplication Agent - identifies duplicate articles.
    
    Responsibilities:
    - Generate embeddings for article
    - Search for similar articles in FAISS
    - Mark as duplicate if similarity exceeds threshold
    """
    article = state.get("current_article")
    
    if article is None:
        return {}
    
    # Generate embedding for title + content
    text = f"{article['title']} {article['content']}"
    embedding = embedding_service.encode(text)
    
    # Flatten if needed
    if embedding.ndim > 1:
        embedding = embedding[0]
    
    # Search for duplicates in FAISS
    duplicates = faiss_service.find_duplicates(
        embedding,
        threshold=settings.similarity_threshold
    )
    
    is_duplicate = False
    duplicate_of_id = None
    similarity_score = 0.0
    
    if duplicates:
        # Check if any match exceeds threshold
        best_match = duplicates[0]  # Highest similarity
        duplicate_of_id, similarity_score = best_match
        
        if similarity_score >= settings.similarity_threshold:
            is_duplicate = True
            print(f"Duplicate detected: '{article['title'][:50]}...' matches article {duplicate_of_id} (score: {similarity_score:.3f})")
    
    return {
        "embedding": embedding.tolist(),
        "is_duplicate": is_duplicate,
        "duplicate_of_id": duplicate_of_id if is_duplicate else None,
        "similarity_score": similarity_score
    }
