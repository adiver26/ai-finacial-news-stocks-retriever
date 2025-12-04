"""BM25 ranking service for re-ranking search results."""

import math
from rank_bm25 import BM25Okapi
from typing import Optional
import re


class BM25Service:
    """Service for BM25-based document ranking."""
    
    def __init__(self):
        self._bm25: Optional[BM25Okapi] = None
        self._documents: list[str] = []
        self._doc_ids: list[int] = []
    
    def _tokenize(self, text: str) -> list[str]:
        """Simple tokenization for BM25."""
        # Convert to lowercase and split on non-alphanumeric
        text = text.lower()
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    
    def build_index(self, documents: list[tuple[int, str]]):
        """
        Build BM25 index from documents.
        
        Args:
            documents: List of (doc_id, text) tuples
        """
        self._doc_ids = [doc_id for doc_id, _ in documents]
        self._documents = [text for _, text in documents]
        
        tokenized_docs = [self._tokenize(doc) for doc in self._documents]
        self._bm25 = BM25Okapi(tokenized_docs)
    
    def add_document(self, doc_id: int, text: str):
        """
        Add a single document and rebuild index.
        
        Args:
            doc_id: Document ID
            text: Document text
        """
        self._doc_ids.append(doc_id)
        self._documents.append(text)
        
        tokenized_docs = [self._tokenize(doc) for doc in self._documents]
        self._bm25 = BM25Okapi(tokenized_docs)
    
    def score(self, query: str, top_k: int = 10) -> list[tuple[int, float]]:
        """
        Score documents against a query.
        
        Args:
            query: Search query
            top_k: Number of top results to return
        
        Returns:
            List of (doc_id, score) tuples sorted by score descending
        """
        if self._bm25 is None or len(self._documents) == 0:
            return []
        
        tokenized_query = self._tokenize(query)
        scores = self._bm25.get_scores(tokenized_query)
        
        # Pair doc_ids with scores and sort
        doc_scores = list(zip(self._doc_ids, scores))
        doc_scores.sort(key=lambda x: x[1], reverse=True)
        
        return doc_scores[:top_k]
    
    def rerank(
        self,
        query: str,
        candidate_ids: list[int],
        candidate_texts: list[str],
        semantic_scores: list[float],
        alpha: float = 0.5
    ) -> list[tuple[int, float]]:
        """
        Re-rank candidates using hybrid BM25 + semantic scores.
        
        Args:
            query: Search query
            candidate_ids: List of document IDs
            candidate_texts: List of document texts
            semantic_scores: Semantic similarity scores for each candidate
            alpha: Weight for semantic score (1-alpha for BM25)
        
        Returns:
            Re-ranked list of (doc_id, combined_score) tuples
        """
        if not candidate_ids:
            return []
        
        # Build temporary BM25 index for candidates
        tokenized_docs = [self._tokenize(text) for text in candidate_texts]
        temp_bm25 = BM25Okapi(tokenized_docs)
        
        tokenized_query = self._tokenize(query)
        bm25_scores = temp_bm25.get_scores(tokenized_query)
        
        # Normalize BM25 scores
        max_bm25 = max(bm25_scores) if max(bm25_scores) > 0 else 1.0
        normalized_bm25 = [s / max_bm25 for s in bm25_scores]
        
        # Combine scores
        combined = []
        for i, doc_id in enumerate(candidate_ids):
            combined_score = alpha * semantic_scores[i] + (1 - alpha) * normalized_bm25[i]
            combined.append((doc_id, combined_score))
        
        # Sort by combined score
        combined.sort(key=lambda x: x[1], reverse=True)
        
        return combined
    
    def get_document_count(self) -> int:
        """Get the number of indexed documents."""
        return len(self._documents)


# Singleton instance
bm25_service = BM25Service()
