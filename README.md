# Contract Intelligence API

A production-grade API for intelligent contract analysis, field extraction, question answering, and risk auditing. Built with FastAPI, LangChain, and ChromaDB for RAG-based document analysis.

## 🎯 Features

- **PDF Ingestion**: Upload and process multiple contract PDFs with metadata storage
- **Field Extraction**: Extract structured data (parties, dates, terms, liability caps, signatories) using LLM
- **RAG-based QA**: Answer questions grounded in uploaded contracts with citations
- **Clause Risk Audit**: Automatically detect risky clauses (auto-renewal, unlimited liability, broad indemnity)
- **Streaming Responses**: SSE-based token streaming for real-time answers
- **Metrics & Health Checks**: Built-in monitoring endpoints
- **SQLite Storage**: Lightweight persistence with caching for fast retrieval
- **Vectorstore Caching**: ChromaDB for efficient semantic search

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose (recommended)
- Python 3.11+
- OpenAI API Key (for GPT-3.5-turbo)

### Setup with Docker

```bash
# Clone/navigate to project
cd contract_intelligence_api

# Set environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run with Docker Compose
docker-compose up --build

# API available at http://localhost:8000
```

### Setup without Docker

```bash
# Create virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment
cp .env.example .env
# Edit .env with your OpenAI API key

# Run server
uvicorn app.main:app --reload

# Access docs at http://localhost:8000/docs
```

## 📚 API Endpoints

### 1. Ingest PDFs
```http
POST /ingest
Content-Type: multipart/form-data

files: [pdf1.pdf, pdf2.pdf, ...]
```

**Response:**
```json
{
  "document_ids": ["doc_abc123_1701234567", "doc_def456_1701234568"],
  "count": 2,
  "timestamp": "2024-12-07T12:34:56Z"
}
```

### 2. Extract Structured Fields
```http
POST /extract
Content-Type: application/json

{
  "document_ids": ["doc_abc123_1701234567"]
}
```

**Response:**
```json
[
  {
    "document_id": "doc_abc123_1701234567",
    "parties": ["Company A Inc.", "Company B Ltd."],
    "effective_date": "2024-01-01",
    "term": "3 years",
    "governing_law": "California, USA",
    "payment_terms": "Net 30 days",
    "termination": "Either party may terminate with 30 days written notice",
    "auto_renewal": true,
    "confidentiality": "5 years post-termination",
    "indemnity": "Each party indemnifies the other for third-party claims",
    "liability_cap": {
      "amount": 1000000,
      "currency": "USD"
    },
    "signatories": [
      {
        "name": "John Doe",
        "title": "CEO"
      }
    ],
    "extraction_confidence": 0.92
  }
]
```

### 3. Ask Questions (RAG)
```http
POST /ask
Content-Type: application/json

{
  "document_ids": ["doc_abc123_1701234567"],
  "question": "What is the payment schedule?"
}
```

**Response:**
```json
{
  "answer": "According to Section 4.2, payments are due net 30 days from invoice date. The client must submit invoices monthly for services rendered.",
  "citations": [
    {
      "document_id": "doc_abc123_1701234567",
      "page": 3,
      "char_start": 1250,
      "char_end": 1380,
      "text": "Payments are due net 30 days..."
    }
  ],
  "confidence": 0.89
}
```

### 4. Audit Clauses
```http
POST /audit
Content-Type: application/json

{
  "document_ids": ["doc_abc123_1701234567"]
}
```

**Response:**
```json
{
  "findings": [
    {
      "clause_type": "auto-renewal",
      "severity": "high",
      "description": "Auto-renewal with only 15 days notice period (less than 30 days)",
      "evidence": [
        {
          "document_id": "doc_abc123_1701234567",
          "page": 5,
          "char_start": 2100,
          "char_end": 2250,
          "text": "This agreement shall auto-renew unless either party..."
        }
      ],
      "recommendation": "Negotiate for 30+ days notice period or opt-out provision"
    },
    {
      "clause_type": "liability-cap",
      "severity": "low",
      "description": "Liability cap is reasonable at 1M USD",
      "evidence": [],
      "recommendation": "Acceptable"
    }
  ],
  "total_risk_score": 45.5,
  "timestamp": "2024-12-07T12:34:56Z"
}
```

### 5. Stream Answers
```http
GET /ask/stream?document_ids=doc_abc123_1701234567&question=What+is+the+term+length?
```

Returns Server-Sent Events with real-time token streaming:
```
data: {"token": "The "}
data: {"token": "agreement "}
data: {"token": "term "}
data: {"token": "is "}
data: {"token": "3 "}
data: {"token": "years"}
```

### 6. Health & Metrics

```http
GET /healthz
```

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-12-07T12:34:56Z"
}
```

```http
GET /metrics
```

```json
{
  "documents_ingested": 15,
  "total_extractions": 42,
  "total_questions": 128,
  "total_audits": 15,
  "avg_processing_time_ms": 245.3,
  "uptime_seconds": 86400
}
```

## 📖 Example PDFs

The API is designed to work with standard business contracts. Here are freely available examples:

1. **Sample NDA Template**
   - [Rocket Lawyer Sample NDA](https://www.rocketlawyer.com/templates/nondisclosure-agreement)
   - Common structure with confidentiality clauses, auto-renewal, liability caps

2. **Master Service Agreement (MSA)**
   - [HubSpot MSA Template](https://www.hubspot.com/free-templates/master-service-agreement)
   - Includes payment terms, termination, indemnification

3. **Software License Agreement**
   - [Apache Software License](https://www.apache.org/licenses/LICENSE-2.0)
   - Complex terms, IP ownership, liability limitations

4. **Service Terms of Service (ToS)**
   - [Stripe Services Agreement](https://stripe.com/legal/services-agreement/gb)
   - Real-world example with comprehensive terms

5. **Employment Agreement**
   - [SHRM Employment Agreement Template](https://www.shrm.org/resourcesandtools/tools-and-samples/policies/pages/default.aspx)
   - Confidentiality, IP assignment, termination

**To use these:**
```bash
# Download public PDFs and place in a test directory
curl -o sample_nda.pdf https://example.com/nda.pdf

# Upload via API
curl -X POST -F "files=@sample_nda.pdf" \
  http://localhost:8000/ingest
```

## 🏗️ Project Structure

```
contract_intelligence_api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app & endpoints
│   ├── config.py            # Configuration & settings
│   ├── models/
│   │   ├── schemas.py       # Pydantic schemas (request/response)
│   ├── db/
│   │   ├── database.py      # SQLAlchemy models & DB setup
│   ├── services/
│   │   ├── pdf_processor.py # PDF text extraction
│   │   ├── extraction_service.py # Field extraction with LLM
│   │   ├── rag_service.py   # RAG with ChromaDB
│   │   ├── audit_service.py # Risk auditing
├── tests/
│   └── test_api.py          # Integration tests
├── uploads/                 # Uploaded PDFs
├── vectorstore/             # ChromaDB vector index
├── Dockerfile               # Container image
├── docker-compose.yml       # Multi-container setup
├── requirements.txt         # Python dependencies
├── .env.example             # Environment template
└── README.md               # This file
```

## 🔧 Environment Variables

```env
# Required
OPENAI_API_KEY=sk-...          # OpenAI API key for GPT-3.5-turbo

# Optional
DATABASE_URL=sqlite:///./contracts.db
UPLOAD_DIR=./uploads
VECTORSTORE_DIR=./vectorstore
LOG_LEVEL=INFO
WEBHOOK_TIMEOUT=30
MAX_UPLOAD_SIZE_MB=50
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

## 📊 Data Models

### Document
- `id`: Unique document identifier
- `filename`: Original filename
- `filepath`: Storage path
- `file_size`: Size in bytes
- `page_count`: Number of pages
- `raw_text`: Extracted text
- `upload_date`: Upload timestamp
- `status`: processing/completed/error

### Extracted Fields
- `parties[]`: Contract parties
- `effective_date`: Start date
- `term`: Duration
- `governing_law`: Jurisdiction
- `payment_terms`: Payment schedule
- `termination`: Termination conditions
- `auto_renewal`: Boolean flag
- `confidentiality`: Confidentiality terms
- `indemnity`: Indemnification clause
- `liability_cap`: {amount, currency}
- `signatories[]`: {name, title}

### Risk Findings
- `clause_type`: Type of clause (e.g., auto-renewal, liability)
- `severity`: critical/high/medium/low
- `description`: Risk description
- `evidence[]`: Citation spans with context
- `recommendation`: Remediation suggestion

## 🚀 Performance Considerations

### Caching Strategy
- **Extraction Cache**: Results cached in SQLite (no re-extraction)
- **Audit Cache**: Risk findings cached by document
- **Vector Cache**: ChromaDB persists embeddings to disk

### Optimization
- Chunk size: 1000 tokens (tunable in config)
- Overlap: 200 tokens for context preservation
- Max batch size: Limited by OpenAI rate limits
- Concurrent uploads: Async file handling

### Scaling
- For large deployments, consider:
  - PostgreSQL instead of SQLite
  - Redis for distributed caching
  - Kubernetes orchestration
  - LangSmith for tracing/observability

## 🧪 Testing

```bash
# Run unit tests
pytest tests/

# Test with curl
curl http://localhost:8000/healthz

# Test with Python requests
python tests/test_api.py
```

## 🔐 Security Notes

- ✅ Input validation on file uploads (size, type)
- ✅ SQL injection prevention (SQLAlchemy ORM)
- ✅ API key protection (.env not in git)
- ⚠️ Add authentication (JWT, API keys) for production
- ⚠️ Use HTTPS in production
- ⚠️ Implement rate limiting
- ⚠️ Add CORS configuration as needed

## 📝 API Documentation

Full OpenAPI/Swagger docs available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🤝 Contributing

Development workflow:
```bash
# Install dev dependencies
pip install pytest pytest-asyncio httpx

# Run in development mode
uvicorn app.main:app --reload --host 0.0.0.0

# Tests
pytest tests/ -v
```

## 📄 License

MIT License - See LICENSE file for details

## 🔗 Links

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

## ⚡ Next Steps

1. Set `OPENAI_API_KEY` in `.env`
2. Download sample PDFs (see Examples section)
3. Start API with `docker-compose up`
4. Upload PDFs via `/ingest`
5. Extract fields via `/extract`
6. Ask questions via `/ask`
7. Audit risks via `/audit`

---

**Built with ❤️ for production contract intelligence**
