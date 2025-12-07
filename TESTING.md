# Testing Guide

## Quick Test

### 1. Health Check

```bash
curl http://localhost:8000/healthz
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-12-07T12:34:56.789123Z"
}
```

### 2. View Documentation

Open browser to: http://localhost:8000/docs

This loads Swagger UI with interactive API explorer.

---

## Manual Testing with cURL

### A. Ingest PDF

```bash
# Single file
curl -X POST -F "files=@sample_contract.pdf" \
  http://localhost:8000/ingest

# Multiple files
curl -X POST \
  -F "files=@contract1.pdf" \
  -F "files=@contract2.pdf" \
  http://localhost:8000/ingest
```

**Expected Response:**
```json
{
  "document_ids": ["doc_abc123_1701234567"],
  "count": 1,
  "timestamp": "2024-12-07T12:34:56.789123Z"
}
```

Save the `document_ids` for next steps.

### B. Extract Fields

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{
    "document_ids": ["doc_abc123_1701234567"]
  }' | jq .
```

**Expected Response:**
```json
[
  {
    "document_id": "doc_abc123_1701234567",
    "parties": ["Company A", "Company B"],
    "effective_date": "2024-01-01",
    "term": "3 years",
    "governing_law": "California",
    "payment_terms": "Net 30",
    "auto_renewal": true,
    "confidentiality": "5 years",
    "indemnity": "Mutual",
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

### C. Ask Questions

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "document_ids": ["doc_abc123_1701234567"],
    "question": "What is the payment term?"
  }' | jq .
```

**Expected Response:**
```json
{
  "answer": "According to the contract, the payment terms are Net 30 days from invoice date.",
  "citations": [
    {
      "document_id": "doc_abc123_1701234567",
      "page": 2,
      "char_start": 450,
      "char_end": 520,
      "text": "Payment terms are net 30 days..."
    }
  ],
  "confidence": 0.85
}
```

### D. Audit Clauses

```bash
curl -X POST http://localhost:8000/audit \
  -H "Content-Type: application/json" \
  -d '{
    "document_ids": ["doc_abc123_1701234567"]
  }' | jq .
```

**Expected Response:**
```json
{
  "findings": [
    {
      "clause_type": "auto-renewal",
      "severity": "high",
      "description": "Auto-renewal with 15 days notice (less than 30 days recommended)",
      "evidence": [
        {
          "document_id": "doc_abc123_1701234567",
          "page": 3,
          "char_start": 1200,
          "char_end": 1350,
          "text": "shall automatically renew unless notice is provided..."
        }
      ],
      "recommendation": "Negotiate for 30+ days notice period"
    }
  ],
  "total_risk_score": 45.5,
  "timestamp": "2024-12-07T12:34:56.789123Z"
}
```

### E. Stream Answer

```bash
curl -X GET "http://localhost:8000/ask/stream?document_ids=doc_abc123_1701234567&question=What%20is%20the%20term%20length?" \
  -N  # Don't buffer
```

**Expected Response (Server-Sent Events):**
```
data: {"token": "The "}
data: {"token": "agreement "}
data: {"token": "term "}
data: {"token": "is "}
data: {"token": "three "}
data: {"token": "years"}
data: {"complete": true}
```

### F. Get Metrics

```bash
curl http://localhost:8000/metrics | jq .
```

**Expected Response:**
```json
{
  "documents_ingested": 5,
  "total_extractions": 12,
  "total_questions": 48,
  "total_audits": 5,
  "avg_processing_time_ms": 245.3,
  "uptime_seconds": 3600
}
```

---

## Python Testing

### Using example_client.py

```bash
# Install requests
pip install requests

# Run client
python example_client.py
```

### With Python Requests

```python
import requests

BASE_URL = "http://localhost:8000"

# Health check
response = requests.get(f"{BASE_URL}/healthz")
print(response.json())

# Ingest
with open("contract.pdf", "rb") as f:
    files = {"files": (f.name, f, "application/pdf")}
    response = requests.post(f"{BASE_URL}/ingest", files=files)
    doc_id = response.json()["document_ids"][0]

# Extract
response = requests.post(
    f"{BASE_URL}/extract",
    json={"document_ids": [doc_id]}
)
print(response.json())

# Ask
response = requests.post(
    f"{BASE_URL}/ask",
    json={
        "document_ids": [doc_id],
        "question": "What is the payment term?"
    }
)
print(response.json())

# Audit
response = requests.post(
    f"{BASE_URL}/audit",
    json={"document_ids": [doc_id]}
)
print(response.json())
```

---

## Unit Tests

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_api.py::test_healthz -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

### Test File Structure

```
tests/
├── __init__.py
├── test_api.py           # Endpoint tests
├── test_extraction.py    # Service tests
├── test_rag.py          # RAG tests
└── test_audit.py        # Audit tests
```

### Example Test

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
```

---

## Integration Test Workflow

```python
"""
Full end-to-end workflow test
"""
import tempfile
import requests
from pathlib import Path

BASE_URL = "http://localhost:8000"

# 1. Create test PDF
# (Skip if you have sample PDFs)

# 2. Health check
r = requests.get(f"{BASE_URL}/healthz")
assert r.status_code == 200
print("✅ Health check passed")

# 3. Ingest
with open("sample_contract.pdf", "rb") as f:
    files = {"files": (f.name, f)}
    r = requests.post(f"{BASE_URL}/ingest", files=files)
    assert r.status_code == 200
    doc_id = r.json()["document_ids"][0]
    print(f"✅ Ingested as {doc_id}")

# 4. Extract
r = requests.post(f"{BASE_URL}/extract", json={"document_ids": [doc_id]})
assert r.status_code == 200
extraction = r.json()[0]
print(f"✅ Extracted parties: {extraction['parties']}")

# 5. Ask
r = requests.post(f"{BASE_URL}/ask", json={
    "document_ids": [doc_id],
    "question": "What is the term?"
})
assert r.status_code == 200
answer = r.json()
print(f"✅ Answer: {answer['answer']}")

# 6. Audit
r = requests.post(f"{BASE_URL}/audit", json={"document_ids": [doc_id]})
assert r.status_code == 200
audit = r.json()
print(f"✅ Found {len(audit['findings'])} risk findings")
print(f"   Risk score: {audit['total_risk_score']}")

# 7. Metrics
r = requests.get(f"{BASE_URL}/metrics")
metrics = r.json()
print(f"✅ Documents ingested: {metrics['documents_ingested']}")
print(f"   Questions answered: {metrics['total_questions']}")
```

---

## Performance Testing with Locust

```bash
pip install locust
```

```python
# locustfile.py
from locust import HttpUser, task, between

class ContractAPIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task(3)
    def healthz(self):
        self.client.get("/healthz")
    
    @task(1)
    def metrics(self):
        self.client.get("/metrics")

# Run: locust -f locustfile.py
```

---

## Load Testing

```bash
# Using Apache Bench
ab -n 1000 -c 10 http://localhost:8000/healthz

# Using wrk
wrk -t4 -c100 -d30s http://localhost:8000/healthz
```

---

## Error Testing

### Invalid File Type

```bash
curl -X POST -F "files=@test.txt" \
  http://localhost:8000/ingest
```

Expected: 400 Bad Request

### Non-existent Document

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"document_ids": ["invalid_id"]}'
```

Expected: 404 Not Found

### Missing OpenAI Key

If `OPENAI_API_KEY` not set:

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"document_ids": ["doc_id"]}'
```

Expected: 503 Service Unavailable

### File Too Large

```bash
# Create large file > 50MB (default limit)
dd if=/dev/zero of=large.bin bs=1M count=100

# Try to upload
curl -X POST -F "files=@large.pdf" \
  http://localhost:8000/ingest
```

Expected: 413 Payload Too Large

---

## Debugging

### Enable Debug Logging

```python
# In app/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

Or via environment:
```bash
LOG_LEVEL=DEBUG uvicorn app.main:app --reload
```

### Check Database

```python
import sqlite3

conn = sqlite3.connect("contracts.db")
cursor = conn.cursor()

# List tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print(cursor.fetchall())

# Check documents
cursor.execute("SELECT id, filename, status FROM documents")
print(cursor.fetchall())

# Check extractions
cursor.execute("SELECT document_id, parties FROM extraction_cache")
print(cursor.fetchall())

conn.close()
```

### Monitor Vector Store

```bash
# Check ChromaDB collections
ls -la vectorstore/

# Check file sizes
du -sh vectorstore/
```

---

## Checklist

- [ ] API starts without errors
- [ ] `/healthz` returns 200
- [ ] `/docs` loads Swagger UI
- [ ] Can ingest sample PDFs
- [ ] Field extraction works
- [ ] Questions can be asked
- [ ] Risk audit detects issues
- [ ] Streaming endpoint works
- [ ] Metrics endpoint shows activity
- [ ] Database persists data
- [ ] No memory leaks (check over 1 hour)
- [ ] Error handling works properly
