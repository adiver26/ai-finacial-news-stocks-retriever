# AI-Powered Financial News Intelligence System

An intelligent multi-agent system built with LangGraph that processes real-time financial news, eliminates redundancy, extracts market entities, and provides context-aware query responses for traders and investors.

## Features

- **Intelligent Deduplication**: Semantic similarity detection using sentence transformers (≥95% accuracy target)
- **Entity Extraction**: SpaCy NER + custom financial rules for companies, sectors, regulators
- **Stock Impact Mapping**: Automatic mapping to NSE stocks with confidence scores
- **Context-Aware Queries**: Natural language queries with entity expansion
- **Hybrid Search**: FAISS semantic search + BM25 re-ranking
- **LLM Integration**: Gemini-powered response generation


## Tech Stack

| Component | Technology |
|-----------|------------|
| Agent Framework | LangGraph |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| NER | spaCy (en_core_web_sm) |
| Vector DB | FAISS |
| Structured DB | SQLite |
| Re-ranking | BM25 |
| API | FastAPI |

## Setup

### Prerequisites

- Docker

### Docker Setup (Recommended)

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# 2. Build and run
docker-compose up --build

# Server starts at http://localhost:8000
# Polling starts automatically (5 articles every 5 seconds)
# Access Query, stats endpoints via cURL/Postman directly, no need to poll
```

### Local Setup (Development)

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 3. Configure environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# 4. Run server
python -m app.main
```

## API Usage

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/health` | Health check |
| `POST` | `/api/v1/query` | Natural language query |
| `GET` | `/api/v1/news` | List all news |
| `GET` | `/api/v1/news/{id}` | Get specific article |
| `GET` | `/api/v1/stocks` | List all stocks |
| `GET` | `/api/v1/stocks/{symbol}` | Stock-specific news |
| `GET` | `/api/v1/sectors` | List all sectors |
| `GET` | `/api/v1/sectors/{sector}` | Sector news |
| `GET` | `/api/v1/stats` | System statistics |
| `GET` | `/api/v1/polling/status` | Polling status |
| `POST` | `/api/v1/polling/start` | Start polling |
| `POST` | `/api/v1/polling/stop` | Stop polling |

### Example API Calls

```bash
# Health check
curl http://localhost:8000/api/v1/health

# System statistics
curl http://localhost:8000/api/v1/stats

# Company query
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "HDFC Bank news"}'

# Sector query
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Banking sector update"}'

# Regulator query
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "RBI policy changes"}'

# List news articles
curl http://localhost:8000/api/v1/news?limit=10

# Get stock-specific news
curl http://localhost:8000/api/v1/stocks/HDFCBANK

# Get sector news
curl http://localhost:8000/api/v1/sectors/Banking

# Polling control
curl -X POST http://localhost:8000/api/v1/polling/stop
curl -X POST http://localhost:8000/api/v1/polling/start
curl http://localhost:8000/api/v1/polling/status
```

### Swagger UI

Open http://localhost:8000/docs for interactive API documentation.

## Query Behavior

| Query | Expected Results | Reasoning |
|-------|------------------|-----------|
| "HDFC Bank news" | Direct + Sector news | Company → Banking sector expansion |
| "Banking sector update" | All banking articles | Sector-wide search |
| "RBI policy changes" | Regulator articles | Filter by entity type |
| "Interest rate impact" | Semantic matches | Theme-based search |

## 🔧 Configuration

Edit `.env` file:

```env
GOOGLE_API_KEY=your_key_here      # Required for LLM
POLLING_INTERVAL_SECONDS=5         # Polling frequency
POLLING_BATCH_SIZE=5               # Articles per batch
SIMILARITY_THRESHOLD=0.85          # Deduplication threshold
```


## Performance Targets

- **Deduplication Accuracy**: ≥95%
- **Entity Extraction Precision**: ≥90%
- **Query Response Time**: <500ms
- **Polling**: 5 articles every 5 seconds

