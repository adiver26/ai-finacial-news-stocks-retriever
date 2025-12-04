"""FAISS vector database service."""

import os
import numpy as np
import faiss
from typing import Optional
from pathlib import Path
from app.config import settings


class FAISSService:
    """Service for FAISS vector similarity search."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        self._index: Optional[faiss.IndexFlatIP] = None
        self._id_map: dict[int, int] = {}  # faiss_idx -> article_id
        self._reverse_map: dict[int, int] = {}  # article_id -> faiss_idx
        self._dimension: int = 384  # Default for all-MiniLM-L6-v2
        self._index_path = Path(settings.faiss_index_path)
    
    def initialize(self, dimension: int = 384):
        """
        Initialize or load the FAISS index.
        
        Args:
            dimension: Embedding dimension
        """
        self._dimension = dimension
        
        # Try to load existing index
        if self._load_index():
            print(f"Loaded existing FAISS index with {self._index.ntotal} vectors")
        else:
            # Create new index (Inner Product for cosine similarity with normalized vectors)
            self._index = faiss.IndexFlatIP(dimension)
            print(f"Created new FAISS index with dimension {dimension}")
    
    def _load_index(self) -> bool:
        """Load index from disk if it exists."""
        index_file = self._index_path / "index.faiss"
        map_file = self._index_path / "id_map.npy"
        
        if index_file.exists() and map_file.exists():
            try:
                self._index = faiss.read_index(str(index_file))
                id_map_array = np.load(str(map_file), allow_pickle=True).item()
                self._id_map = id_map_array.get("id_map", {})
                self._reverse_map = id_map_array.get("reverse_map", {})
                return True
            except Exception as e:
                print(f"Error loading FAISS index: {e}")
                return False
        return False
    
    def save_index(self):
        """Save index to disk."""
        self._index_path.mkdir(parents=True, exist_ok=True)
        
        index_file = self._index_path / "index.faiss"
        map_file = self._index_path / "id_map.npy"
        
        faiss.write_index(self._index, str(index_file))
        np.save(str(map_file), {"id_map": self._id_map, "reverse_map": self._reverse_map})
    
    def add_embedding(self, article_id: int, embedding: np.ndarray) -> int:
        """
        Add an embedding to the index.
        
        Args:
            article_id: Article ID from database
            embedding: Embedding vector (normalized)
        
        Returns:
            FAISS index position
        """
        if self._index is None:
            self.initialize()
        
        # Ensure embedding is 2D
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)
        
        # Get current index position
        faiss_idx = self._index.ntotal
        
        # Add to index
        self._index.add(embedding.astype(np.float32))
        
        # Update mappings
        self._id_map[faiss_idx] = article_id
        self._reverse_map[article_id] = faiss_idx
        
        return faiss_idx
    
    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 10,
        threshold: float = 0.0
    ) -> list[tuple[int, float]]:
        """
        Search for similar embeddings.
        
        Args:
            query_embedding: Query embedding vector (normalized)
            k: Number of results to return
            threshold: Minimum similarity threshold
        
        Returns:
            List of (article_id, similarity_score) tuples
        """
        if self._index is None or self._index.ntotal == 0:
            return []
        
        # Ensure embedding is 2D
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        # Limit k to available vectors
        k = min(k, self._index.ntotal)
        
        # Search
        scores, indices = self._index.search(query_embedding.astype(np.float32), k)
        
        # Map back to article IDs and filter by threshold
        results = []
        for idx, score in zip(indices[0], scores[0]):
            if idx >= 0 and score >= threshold:
                article_id = self._id_map.get(int(idx))
                if article_id is not None:
                    results.append((article_id, float(score)))
        
        return results
    
    def find_duplicates(
        self,
        embedding: np.ndarray,
        threshold: float = 0.85,
        exclude_id: Optional[int] = None
    ) -> list[tuple[int, float]]:
        """
        Find potential duplicate articles based on embedding similarity.
        
        Args:
            embedding: Article embedding
            threshold: Similarity threshold for considering as duplicate
            exclude_id: Article ID to exclude from results
        
        Returns:
            List of (article_id, similarity_score) for potential duplicates
        """
        results = self.search(embedding, k=10, threshold=threshold)
        
        if exclude_id is not None:
            results = [(aid, score) for aid, score in results if aid != exclude_id]
        
        return results
    
    def get_embedding_by_id(self, article_id: int) -> Optional[np.ndarray]:
        """Get embedding for an article ID."""
        if article_id not in self._reverse_map:
            return None
        
        faiss_idx = self._reverse_map[article_id]
        return self._index.reconstruct(faiss_idx)
    
    def get_total_vectors(self) -> int:
        """Get total number of vectors in index."""
        return self._index.ntotal if self._index else 0
    
    def clear(self):
        """Clear the index."""
        self._index = faiss.IndexFlatIP(self._dimension)
        self._id_map = {}
        self._reverse_map = {}


# Singleton instance
faiss_service = FAISSService()
