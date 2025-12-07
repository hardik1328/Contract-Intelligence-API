"""
Example client for testing Contract Intelligence API
"""
import requests
import json
from pathlib import Path
from typing import List

BASE_URL = "http://localhost:8000"


class ContractAPIClient:
    """Client for Contract Intelligence API"""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
    
    def healthz(self):
        """Check API health"""
        response = requests.get(f"{self.base_url}/healthz")
        return response.json()
    
    def ingest(self, pdf_paths: List[str]):
        """Ingest PDF files"""
        files = []
        for path in pdf_paths:
            with open(path, 'rb') as f:
                files.append(('files', (Path(path).name, f, 'application/pdf')))
        
        response = requests.post(f"{self.base_url}/ingest", files=files)
        return response.json()
    
    def extract(self, document_ids: List[str]):
        """Extract fields from documents"""
        payload = {"document_ids": document_ids}
        response = requests.post(
            f"{self.base_url}/extract",
            json=payload
        )
        return response.json()
    
    def ask(self, document_ids: List[str], question: str):
        """Ask a question about documents"""
        payload = {
            "document_ids": document_ids,
            "question": question
        }
        response = requests.post(f"{self.base_url}/ask", json=payload)
        return response.json()
    
    def audit(self, document_ids: List[str]):
        """Audit documents for risk"""
        payload = {"document_ids": document_ids}
        response = requests.post(f"{self.base_url}/audit", json=payload)
        return response.json()
    
    def metrics(self):
        """Get API metrics"""
        response = requests.get(f"{self.base_url}/metrics")
        return response.json()


def main():
    """Example usage"""
    client = ContractAPIClient()
    
    # 1. Check health
    print("📋 Checking health...")
    health = client.healthz()
    print(f"Status: {health['status']}")
    
    # 2. Ingest PDFs
    # Example: client.ingest(["sample_nda.pdf", "sample_msa.pdf"])
    # For now, we'll use dummy IDs
    
    print("\n📚 Available endpoints:")
    print("  POST /ingest - Upload PDFs")
    print("  POST /extract - Extract fields")
    print("  POST /ask - Ask questions")
    print("  POST /audit - Audit for risks")
    print("  GET /metrics - Get metrics")
    print("  GET /docs - Swagger documentation")
    
    print("\n💡 Example usage:")
    print("""
    # 1. Upload PDFs
    curl -X POST -F "files=@contract.pdf" http://localhost:8000/ingest
    
    # Response:
    # {"document_ids": ["doc_abc123..."], "count": 1, "timestamp": "..."}
    
    # 2. Extract fields
    curl -X POST http://localhost:8000/extract \\
      -H "Content-Type: application/json" \\
      -d '{"document_ids": ["doc_abc123..."]}'
    
    # 3. Ask question
    curl -X POST http://localhost:8000/ask \\
      -H "Content-Type: application/json" \\
      -d '{
        "document_ids": ["doc_abc123..."],
        "question": "What is the payment term?"
      }'
    
    # 4. Audit risk
    curl -X POST http://localhost:8000/audit \\
      -H "Content-Type: application/json" \\
      -d '{"document_ids": ["doc_abc123..."]}'
    """)


if __name__ == "__main__":
    main()
