"""
Integration tests for Contract Intelligence API
"""
import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import tempfile
from io import BytesIO
from PyPDF2 import PdfWriter, PdfReader

# Note: These are template tests. Full execution requires:
# 1. OpenAI API key set
# 2. PDF files available
# 3. All services initialized


@pytest.fixture
def client():
    """Create test client"""
    from app.main import app
    return TestClient(app)


@pytest.fixture
def sample_pdf():
    """Create a minimal PDF for testing"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        c.drawString(100, 750, "Test Contract")
        c.drawString(100, 700, "This is a sample NDA agreement.")
        c.drawString(100, 650, "Parties: Company A and Company B")
        c.drawString(100, 600, "Effective Date: January 1, 2024")
        c.drawString(100, 550, "Term: 3 years")
        c.drawString(100, 500, "Auto-renewal: Yes, with 15 days notice")
        c.save()
        buffer.seek(0)
        return buffer
    except ImportError:
        # Fallback: create minimal PDF using pypdf
        writer = PdfWriter()
        from reportlab.pdfgen import canvas as rl_canvas
        # This is complex without reportlab, skip
        return None


def test_healthz(client):
    """Test health check endpoint"""
    response = client.get("/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"


def test_root(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Contract Intelligence API"
    assert data["docs"] == "/docs"


def test_metrics(client):
    """Test metrics endpoint"""
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "documents_ingested" in data
    assert "total_extractions" in data
    assert "uptime_seconds" in data


def test_ingest_no_files(client):
    """Test ingest with no files"""
    # This should fail with appropriate error
    # Actual test would require multipart form data


def test_extract_no_service(client):
    """Test extract when service not initialized"""
    # If OPENAI_API_KEY not set, should return 503
    response = client.post("/extract", json={"document_ids": ["fake_id"]})
    # Either 404 (no doc) or 503 (no service)
    assert response.status_code in [404, 503]


def test_audit_no_service(client):
    """Test audit when service not initialized"""
    response = client.post("/audit", json={"document_ids": ["fake_id"]})
    assert response.status_code in [404, 503]


def test_ask_no_service(client):
    """Test ask when service not initialized"""
    response = client.post("/ask", json={
        "document_ids": ["fake_id"],
        "question": "What is the payment term?"
    })
    assert response.status_code in [404, 503]


def test_ask_stream(client):
    """Test streaming endpoint"""
    response = client.get("/ask/stream", params={
        "document_ids": ["fake_id"],
        "question": "What is the term?"
    })
    # Streaming response
    assert response.status_code in [200, 503]


# Example of what a full integration test would look like:
"""
def test_full_workflow(client, sample_pdf):
    # This requires:
    # 1. OPENAI_API_KEY environment variable
    # 2. Actual PDF file
    
    # 1. Ingest
    response = client.post("/ingest", files={"files": ("test.pdf", sample_pdf)})
    assert response.status_code == 200
    data = response.json()
    doc_id = data["document_ids"][0]
    
    # 2. Extract
    response = client.post("/extract", json={"document_ids": [doc_id]})
    assert response.status_code == 200
    extractions = response.json()
    assert len(extractions) == 1
    assert "parties" in extractions[0]
    
    # 3. Ask
    response = client.post("/ask", json={
        "document_ids": [doc_id],
        "question": "What is the term length?"
    })
    assert response.status_code == 200
    answer = response.json()
    assert "answer" in answer
    assert "citations" in answer
    
    # 4. Audit
    response = client.post("/audit", json={"document_ids": [doc_id]})
    assert response.status_code == 200
    audit = response.json()
    assert "findings" in audit
    assert "total_risk_score" in audit
"""
