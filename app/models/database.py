"""SQLAlchemy database models."""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime,
    ForeignKey, create_engine, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from app.config import settings

Base = declarative_base()


class NewsArticle(Base):
    """News article model."""
    __tablename__ = "news_articles"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    source = Column(String(200), nullable=False)
    url = Column(String(500), nullable=True)
    published_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Deduplication fields
    is_duplicate = Column(Boolean, default=False)
    duplicate_of_id = Column(Integer, ForeignKey("news_articles.id"), nullable=True)
    embedding_id = Column(Integer, nullable=True)  # FAISS index ID
    
    # Relationships
    entities = relationship("Entity", back_populates="article", cascade="all, delete-orphan")
    stock_impacts = relationship("StockImpact", back_populates="article", cascade="all, delete-orphan")
    duplicates = relationship("NewsArticle", backref="original", remote_side=[id])
    
    __table_args__ = (
        Index("idx_published_at", "published_at"),
        Index("idx_source", "source"),
        Index("idx_is_duplicate", "is_duplicate"),
    )


class Entity(Base):
    """Extracted entity model."""
    __tablename__ = "entities"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer, ForeignKey("news_articles.id"), nullable=False)
    name = Column(String(200), nullable=False)
    entity_type = Column(String(50), nullable=False)  # COMPANY, SECTOR, REGULATOR, PERSON, EVENT
    
    # Relationships
    article = relationship("NewsArticle", back_populates="entities")
    
    __table_args__ = (
        Index("idx_entity_name", "name"),
        Index("idx_entity_type", "entity_type"),
    )


class StockImpact(Base):
    """Stock impact mapping model."""
    __tablename__ = "stock_impacts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer, ForeignKey("news_articles.id"), nullable=False)
    symbol = Column(String(20), nullable=False)
    confidence = Column(Float, nullable=False)
    impact_type = Column(String(50), nullable=False)  # direct, sector, regulatory
    
    # Relationships
    article = relationship("NewsArticle", back_populates="stock_impacts")
    
    __table_args__ = (
        Index("idx_symbol", "symbol"),
        Index("idx_impact_type", "impact_type"),
    )


class Stock(Base):
    """Stock master data model."""
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(20), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    sector = Column(String(100), nullable=False)
    industry = Column(String(100), nullable=False)
    
    __table_args__ = (
        Index("idx_stock_sector", "sector"),
    )


class ProcessingState(Base):
    """Processing state for polling."""
    __tablename__ = "processing_state"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    last_processed_index = Column(Integer, default=0)
    last_poll_time = Column(DateTime, nullable=True)
    total_processed = Column(Integer, default=0)


# Database setup
def get_database_url():
    """Get database URL with proper path."""
    import os
    db_path = settings.data_dir / "news.db"
    return f"sqlite:///{db_path}"


engine = create_engine(get_database_url(), echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database and create tables."""
    Base.metadata.create_all(bind=engine)
    
    # Initialize processing state if not exists
    with SessionLocal() as session:
        state = session.query(ProcessingState).first()
        if not state:
            state = ProcessingState(last_processed_index=0, total_processed=0)
            session.add(state)
            session.commit()


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
