"""Main application entry point."""

import asyncio
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models.database import init_db
from app.api.routes import router
from app.services.embeddings import embedding_service
from app.services.faiss_db import faiss_service
from app.services.polling import polling_service
from app.agents.graph import process_articles


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    print("=" * 60)
    print("Starting Financial News Intelligence System")
    print("=" * 60)
    
    # Initialize database
    print("\n[1/4] Initializing database...")
    init_db()
    
    # Initialize FAISS
    print("[2/4] Initializing FAISS index...")
    embedding_dim = embedding_service.get_embedding_dim()
    faiss_service.initialize(dimension=embedding_dim)
    
    # Load mock data for polling
    print("[3/4] Loading mock news data...")
    polling_service.load_mock_data()
    
    # Set up polling callback
    async def on_new_articles(articles: list[dict]):
        """Callback for processing new articles from polling."""
        print(f"\n--- Processing {len(articles)} new articles ---")
        processed = await process_articles(articles)
        unique_count = sum(1 for a in processed if not a.get("is_duplicate"))
        print(f"Processed: {len(processed)} total, {unique_count} unique, {len(processed) - unique_count} duplicates")
    
    polling_service.set_callback(on_new_articles)
    
    # Start polling service
    print("[4/4] Starting polling service...")
    await polling_service.start()
    
    print("\n" + "=" * 60)
    print("System ready!")
    print(f"API available at http://{settings.api_host}:{settings.api_port}")
    print(f"Docs available at http://{settings.api_host}:{settings.api_port}/docs")
    print("=" * 60 + "\n")
    
    yield
    
    # Shutdown
    print("\nShutting down...")
    await polling_service.stop()
    faiss_service.save_index()
    print("Goodbye!")


# Create FastAPI app
app = FastAPI(
    title="Financial News Intelligence System",
    description="""
    AI-Powered multi-agent system for processing financial news.
    
    Features:
    - Intelligent deduplication using semantic similarity
    - Entity extraction (Companies, Sectors, Regulators)
    - Stock impact mapping with confidence scores
    - Context-aware natural language queries
    - BM25 + Semantic hybrid search
    """,
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Financial News Intelligence System",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


def run_server():
    """Run the FastAPI server."""
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=False
    )


if __name__ == "__main__":
    run_server()
