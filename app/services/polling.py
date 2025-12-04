"""Polling service for news ingestion."""

import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable, Awaitable
from app.config import settings
from app.models.database import SessionLocal, ProcessingState


class PollingService:
    """Service for polling news from mock data source."""
    
    def __init__(self):
        self._mock_data: list[dict] = []
        self._is_running: bool = False
        self._callback: Optional[Callable[[list[dict]], Awaitable[None]]] = None
        self._task: Optional[asyncio.Task] = None
    
    def load_mock_data(self):
        """Load mock news data from JSON file."""
        mock_path = settings.mock_news_path
        
        if not mock_path.exists():
            print(f"Mock data file not found: {mock_path}")
            return
        
        with open(mock_path, 'r') as f:
            data = json.load(f)
            self._mock_data = data.get("articles", [])
        
        print(f"Loaded {len(self._mock_data)} mock articles")
    
    def set_callback(self, callback: Callable[[list[dict]], Awaitable[None]]):
        """Set callback function for processing new articles."""
        self._callback = callback
    
    async def start(self):
        """Start the polling service."""
        if self._is_running:
            print("Polling service is already running")
            return
        
        if not self._mock_data:
            self.load_mock_data()
        
        self._is_running = True
        self._task = asyncio.create_task(self._poll_loop())
        print(f"Polling service started (interval: {settings.polling_interval_seconds}s, batch: {settings.polling_batch_size})")
    
    async def stop(self):
        """Stop the polling service."""
        self._is_running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        print("Polling service stopped")
    
    async def _poll_loop(self):
        """Main polling loop."""
        while self._is_running:
            try:
                articles = await self._fetch_batch()
                
                if articles and self._callback:
                    await self._callback(articles)
                elif not articles:
                    print("All articles processed, polling service completed")
                    self._is_running = False
                    break
                
                await asyncio.sleep(settings.polling_interval_seconds)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Polling error: {e}")
                await asyncio.sleep(settings.polling_interval_seconds)
    
    async def _fetch_batch(self) -> list[dict]:
        """Fetch next batch of articles."""
        with SessionLocal() as session:
            state = session.query(ProcessingState).first()
            if not state:
                state = ProcessingState(last_processed_index=0, total_processed=0)
                session.add(state)
                session.commit()
            
            start_idx = state.last_processed_index
            end_idx = min(start_idx + settings.polling_batch_size, len(self._mock_data))
            
            if start_idx >= len(self._mock_data):
                return []
            
            batch = self._mock_data[start_idx:end_idx]
            
            # Update state
            state.last_processed_index = end_idx
            state.last_poll_time = datetime.utcnow()
            state.total_processed += len(batch)
            session.commit()
            
            print(f"Fetched batch: articles {start_idx+1} to {end_idx} of {len(self._mock_data)}")
            
            return batch
    
    def reset_state(self):
        """Reset processing state to start from beginning."""
        with SessionLocal() as session:
            state = session.query(ProcessingState).first()
            if state:
                state.last_processed_index = 0
                state.total_processed = 0
                state.last_poll_time = None
                session.commit()
        print("Polling state reset")
    
    def get_status(self) -> dict:
        """Get polling service status."""
        with SessionLocal() as session:
            state = session.query(ProcessingState).first()
            
            return {
                "is_running": self._is_running,
                "total_articles": len(self._mock_data),
                "processed": state.last_processed_index if state else 0,
                "remaining": len(self._mock_data) - (state.last_processed_index if state else 0),
                "last_poll_time": state.last_poll_time.isoformat() if state and state.last_poll_time else None,
                "polling_interval": settings.polling_interval_seconds,
                "batch_size": settings.polling_batch_size
            }


# Singleton instance
polling_service = PollingService()
