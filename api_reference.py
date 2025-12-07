#!/usr/bin/env python3
"""
Quick reference for Contract Intelligence API
Run this to see available endpoints and examples
"""

import json
from typing import Dict, Any


def print_section(title: str):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def print_endpoint(method: str, path: str, description: str):
    print(f"  {method:6} {path:30} {description}")


def print_example(language: str, code: str):
    print(f"\n  [{language}]")
    for line in code.split("\n"):
        print(f"  {line}")


API_DOCS = {
    "POST /ingest": {
        "description": "Upload PDF contracts",
        "example": '''curl -X POST -F "files=@contract.pdf" http://localhost:8000/ingest'''
    },
    "POST /extract": {
        "description": "Extract structured fields (parties, dates, etc)",
        "example": '''curl -X POST http://localhost:8000/extract \\
  -H "Content-Type: application/json" \\
  -d '{"document_ids": ["doc_abc123"]}'
'''
    },
    "POST /ask": {
        "description": "Ask questions about contracts (RAG)",
        "example": '''curl -X POST http://localhost:8000/ask \\
  -H "Content-Type: application/json" \\
  -d '{
    "document_ids": ["doc_abc123"],
    "question": "What is the payment term?"
  }'
'''
    },
    "POST /audit": {
        "description": "Detect risky clauses automatically",
        "example": '''curl -X POST http://localhost:8000/audit \\
  -H "Content-Type: application/json" \\
  -d '{"document_ids": ["doc_abc123"]}'
'''
    },
    "GET /ask/stream": {
        "description": "Stream question answers (SSE)",
        "example": '''curl "http://localhost:8000/ask/stream?\\
document_ids=doc_abc123&question=What%20is%20the%20term?"
'''
    },
    "GET /healthz": {
        "description": "Health check",
        "example": '''curl http://localhost:8000/healthz'''
    },
    "GET /metrics": {
        "description": "API usage metrics",
        "example": '''curl http://localhost:8000/metrics'''
    },
}


def main():
    print("\n")
    print("""
 ███████╗ ██████╗ ███╗   ██╗████████╗██████╗  █████╗  ██████╗████████╗
██╔════╝██╔════╝ ████╗  ██║╚══██╔══╝██╔══██╗██╔══██╗██╔════╝╚══██╔══╝
███████╗██║  ███╗██╔██╗ ██║   ██║   ██████╔╝███████║██║        ██║   
╚════██║██║   ██║██║ ██╗██║   ██║   ██╔══██╗██╔══██║██║        ██║   
███████║╚██████╔╝██║  ████║   ██║   ██║  ██║██║  ██║╚██████╗   ██║   
╚══════╝ ╚═════╝ ╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝   ╚═╝   
                                                                        
    Intelligence Contract Analysis API - Quick Reference
    """)
    
    print_section("📚 API ENDPOINTS")
    
    for endpoint, info in API_DOCS.items():
        method = endpoint.split()[0]
        path = endpoint.split()[1]
        description = info["description"]
        print_endpoint(method, path, description)
    
    print_section("🚀 QUICK START")
    
    print("  1. Start the API:")
    print("     $ docker-compose up")
    print("     OR")
    print("     $ python -m venv venv && source venv/bin/activate")
    print("     $ pip install -r requirements.txt")
    print("     $ uvicorn app.main:app --reload")
    
    print("\n  2. Upload contracts:")
    print("     $ curl -X POST -F 'files=@contract.pdf' http://localhost:8000/ingest")
    
    print("\n  3. Extract fields:")
    print("     $ curl -X POST http://localhost:8000/extract \\")
    print("       -H 'Content-Type: application/json' \\")
    print("       -d '{\"document_ids\": [\"doc_xyz123\"]}'")
    
    print("\n  4. Ask questions:")
    print("     $ curl -X POST http://localhost:8000/ask \\")
    print("       -H 'Content-Type: application/json' \\")
    print("       -d '{")
    print("         \"document_ids\": [\"doc_xyz123\"],")
    print("         \"question\": \"What is the payment term?\"")
    print("       }'")
    
    print("\n  5. Audit risks:")
    print("     $ curl -X POST http://localhost:8000/audit \\")
    print("       -H 'Content-Type: application/json' \\")
    print("       -d '{\"document_ids\": [\"doc_xyz123\"]}'")
    
    print_section("📖 DOCUMENTATION")
    
    print("  Interactive Docs:")
    print("    • Swagger UI: http://localhost:8000/docs")
    print("    • ReDoc:      http://localhost:8000/redoc")
    print("    • OpenAPI:    http://localhost:8000/openapi.json")
    
    print("\n  Files:")
    print("    • README.md              - Full documentation")
    print("    • DEPLOYMENT.md          - Production setup")
    print("    • TESTING.md             - Test strategies")
    print("    • example_client.py      - Python client")
    print("    • generate_samples.py    - Sample contract generator")
    
    print_section("🔧 ENVIRONMENT VARIABLES")
    
    env_vars = {
        "OPENAI_API_KEY": "OpenAI API key (REQUIRED)",
        "DATABASE_URL": "SQLite/PostgreSQL URL",
        "UPLOAD_DIR": "PDF upload directory",
        "VECTORSTORE_DIR": "Vector index directory",
        "LOG_LEVEL": "DEBUG/INFO/WARNING/ERROR",
        "MAX_UPLOAD_SIZE_MB": "Max file size (default: 50)",
        "CHUNK_SIZE": "Text chunk size for RAG (default: 1000)",
    }
    
    for var, description in env_vars.items():
        print(f"  {var:25} {description}")
    
    print_section("📊 RESPONSE EXAMPLES")
    
    # Ingest response
    print("  POST /ingest Response:")
    ingest_resp = {
        "document_ids": ["doc_abc123_1701234567"],
        "count": 1,
        "timestamp": "2024-12-07T12:34:56Z"
    }
    print("  " + json.dumps(ingest_resp, indent=2).replace("\n", "\n  "))
    
    # Extract response
    print("\n  POST /extract Response (excerpt):")
    extract_resp = {
        "document_id": "doc_abc123_1701234567",
        "parties": ["Company A Inc.", "Company B Ltd."],
        "effective_date": "2024-01-01",
        "term": "3 years",
        "governing_law": "California",
        "liability_cap": {"amount": 1000000, "currency": "USD"},
        "extraction_confidence": 0.92
    }
    print("  " + json.dumps(extract_resp, indent=2).replace("\n", "\n  "))
    
    # Ask response
    print("\n  POST /ask Response:")
    ask_resp = {
        "answer": "According to Section 4.2, payment terms are Net 30 days.",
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
    print("  " + json.dumps(ask_resp, indent=2).replace("\n", "\n  "))
    
    # Audit response
    print("\n  POST /audit Response (excerpt):")
    audit_resp = {
        "findings": [
            {
                "clause_type": "auto-renewal",
                "severity": "high",
                "description": "Auto-renewal with 15 days notice (< 30 days)",
                "recommendation": "Negotiate for 30+ days notice"
            }
        ],
        "total_risk_score": 45.5
    }
    print("  " + json.dumps(audit_resp, indent=2).replace("\n", "\n  "))
    
    print_section("🐛 TROUBLESHOOTING")
    
    issues = {
        "503 Service Unavailable": "OPENAI_API_KEY not set in .env",
        "404 Document not found": "Invalid document_id - check /ingest response",
        "413 Payload too large": "File > 50MB - increase MAX_UPLOAD_SIZE_MB",
        "Connection refused": "API not running - start with docker-compose or uvicorn",
        "Out of memory": "Too many documents - reduce CHUNK_SIZE or use PostgreSQL",
    }
    
    for issue, solution in issues.items():
        print(f"  • {issue}")
        print(f"    → {solution}\n")
    
    print_section("📞 SUPPORT & RESOURCES")
    
    print("  • Full docs: https://github.com/yourusername/contract-intelligence-api")
    print("  • OpenAI docs: https://platform.openai.com/docs")
    print("  • FastAPI: https://fastapi.tiangolo.com/")
    print("  • LangChain: https://python.langchain.com/")
    
    print_section("✨ FEATURES")
    
    features = [
        "PDF ingestion & text extraction",
        "Structured field extraction (LLM-based)",
        "RAG-powered question answering",
        "Clause-risk auditing with severity scoring",
        "Real-time streaming responses",
        "SQLite/PostgreSQL persistence",
        "ChromaDB vector indexing",
        "Extraction & audit caching",
        "Health checks & metrics",
        "Docker & Kubernetes ready",
    ]
    
    for feature in features:
        print(f"  ✓ {feature}")
    
    print("\n")


if __name__ == "__main__":
    main()
