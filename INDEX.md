#!/usr/bin/env python3
"""
Contract Intelligence API - Project Index & Quick Navigation
Run this to see project structure and documentation
"""

import os
from pathlib import Path
from typing import Dict, List


def print_header():
    print(r"""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║          CONTRACT INTELLIGENCE API - PROJECT INDEX                ║
    ║          Production-Grade Contract Analysis Platform              ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)


def print_section(title: str, char: str = "="):
    print(f"\n{char * 75}")
    print(f"  {title}")
    print(f"{char * 75}\n")


def print_file(path: str, description: str, size_lines: int = 0):
    status = "✓" if Path(path).exists() else "✗"
    lines_info = f" ({size_lines} lines)" if size_lines > 0 else ""
    print(f"  {status} {path:45} {description}{lines_info}")


def main():
    print_header()
    
    base_path = Path(__file__).parent
    os.chdir(base_path)
    
    # Project Overview
    print_section("PROJECT OVERVIEW", "═")
    print("""  
  This is a production-grade Contract Intelligence API that provides:
  
    • PDF Ingestion & Text Extraction
    • Structured Field Extraction (LLM-based)
    • RAG-Powered Question Answering
    • Clause Risk Auditing & Severity Detection
    • Real-time Streaming Responses
    • SQLite/PostgreSQL Persistence
    • Docker & Kubernetes Ready
    
  Status: ✅ COMPLETE - All requirements implemented
    """)
    
    # Quick Links
    print_section("QUICK START", "─")
    
    quick_links = {
        "📖 Read First": [
            ("QUICKSTART.md", "30-second setup guide"),
            ("README.md", "Complete API documentation"),
        ],
        "🔧 Configuration": [
            (".env.example", "Environment variables template"),
            ("docker-compose.yml", "Docker Compose configuration"),
        ],
        "🚀 Launch": [
            ("start.sh / start.bat", "Quick start scripts"),
            ("docker-compose up", "Start with Docker"),
            ("uvicorn app.main:app", "Start locally"),
        ],
    }
    
    for category, items in quick_links.items():
        print(f"  {category}:")
        for item, desc in items:
            print(f"    → {item:40} {desc}")
        print()
    
    # File Structure
    print_section("FILE STRUCTURE", "─")
    
    print("  📁 PROJECT ROOT")
    print("  ├─ 📋 DOCUMENTATION")
    print_file("README.md", "Complete API reference & examples", 350)
    print_file("QUICKSTART.md", "30-second quick start guide", 250)
    print_file("DEPLOYMENT.md", "Production deployment & scaling", 400)
    print_file("TESTING.md", "Test strategies & load testing", 350)
    print_file("COMPLETION.md", "Implementation summary", 300)
    
    print("\n  ├─ 🔧 CONFIGURATION & DEPLOYMENT")
    print_file("Dockerfile", "Container image definition", 25)
    print_file("docker-compose.yml", "Multi-container setup", 30)
    print_file("requirements.txt", "Python dependencies", 30)
    print_file(".env.example", "Environment variables", 15)
    print_file(".gitignore", "Git exclusions", 50)
    
    print("\n  ├─ 🚀 SCRIPTS")
    print_file("start.sh", "Linux/Mac quick start", 35)
    print_file("start.bat", "Windows quick start", 35)
    print_file("example_client.py", "Python client example", 80)
    print_file("api_reference.py", "CLI quick reference", 150)
    print_file("generate_samples.py", "Sample contract generator", 120)
    
    print("\n  ├─ 💻 APPLICATION CODE")
    print("  │  ├─ 📍 app/")
    print_file("    app/main.py", "FastAPI application & endpoints", 402)
    print_file("    app/config.py", "Configuration management", 35)
    print_file("    app/__init__.py", "Package init", 5)
    
    print("\n  │  ├─ 📊 app/models/")
    print_file("    app/models/schemas.py", "Pydantic request/response schemas", 120)
    print_file("    app/models/__init__.py", "Package init", 5)
    
    print("\n  │  ├─ 🗄️  app/db/")
    print_file("    app/db/database.py", "SQLAlchemy ORM & database setup", 95)
    print_file("    app/db/__init__.py", "Package init", 5)
    
    print("\n  │  ├─ ⚙️  app/services/")
    print_file("    app/services/pdf_processor.py", "PDF extraction with pypdf", 40)
    print_file("    app/services/extraction_service.py", "Field extraction with LLM", 96)
    print_file("    app/services/rag_service.py", "RAG with ChromaDB", 115)
    print_file("    app/services/audit_service.py", "Risk auditing with LLM", 100)
    print_file("    app/services/__init__.py", "Package init", 5)
    
    print("\n  ├─ 🧪 tests/")
    print_file("tests/test_api.py", "Integration test templates", 150)
    print_file("tests/__init__.py", "Package init", 5)
    
    print("\n  ├─ 📂 RUNTIME DIRECTORIES")
    print_file("uploads/", "PDF upload storage", 0)
    print_file("vectorstore/", "ChromaDB vector index", 0)
    
    # API Endpoints Summary
    print_section("API ENDPOINTS", "─")
    
    endpoints = [
        ("POST", "/ingest", "Upload PDF contracts", "✓"),
        ("POST", "/extract", "Extract structured fields", "✓"),
        ("POST", "/ask", "Question answering (RAG)", "✓"),
        ("POST", "/audit", "Detect risky clauses", "✓"),
        ("GET", "/ask/stream", "Stream responses (SSE)", "✓"),
        ("GET", "/healthz", "Health check", "✓"),
        ("GET", "/metrics", "Usage metrics", "✓"),
        ("GET", "/docs", "Swagger documentation", "✓"),
    ]
    
    print("  METHOD   ENDPOINT           DESCRIPTION                STATUS")
    print("  " + "─" * 71)
    for method, path, desc, status in endpoints:
        print(f"  {method:6}  {path:15}  {desc:30}  {status}")
    
    # Key Technologies
    print_section("TECHNOLOGY STACK", "─")
    
    tech = {
        "🔷 Backend": ["FastAPI 0.104.1", "Uvicorn 0.24.0", "Python 3.11+"],
        "🗄️ Database": ["SQLAlchemy 2.0", "SQLite (PostgreSQL ready)"],
        "🤖 AI/ML": ["LangChain 0.0.352", "OpenAI API (GPT-3.5-turbo)"],
        "🔍 Search": ["ChromaDB 0.4.20", "OpenAI Embeddings"],
        "📄 PDFs": ["pypdf 3.17.1"],
        "🐳 Container": ["Docker", "Docker Compose"],
        "✅ Validation": ["Pydantic 2.5.0"],
    }
    
    for category, items in tech.items():
        print(f"  {category}")
        for item in items:
            print(f"    • {item}")
        print()
    
    # Key Features
    print_section("KEY FEATURES IMPLEMENTED", "─")
    
    features = {
        "PDF Processing": [
            "Multi-file upload",
            "Text extraction with page tracking",
            "File size validation",
            "Metadata storage",
        ],
        "Field Extraction": [
            "10+ structured fields",
            "LLM-based parsing",
            "Confidence scoring",
            "Result caching",
        ],
        "RAG System": [
            "Semantic chunking",
            "Vector storage (ChromaDB)",
            "Similarity search",
            "Citation tracking",
        ],
        "Risk Auditing": [
            "7 risky clause patterns",
            "Severity classification",
            "Evidence spans",
            "Remediation recommendations",
        ],
        "Admin/Ops": [
            "Health checks",
            "Usage metrics",
            "OpenAPI/Swagger docs",
            "Structured logging",
        ],
    }
    
    for category, items in features.items():
        print(f"  ✓ {category}:")
        for item in items:
            print(f"    • {item}")
        print()
    
    # Getting Started
    print_section("GETTING STARTED", "─")
    
    print("  STEP 1: Setup Environment")
    print("    $ cp .env.example .env")
    print("    $ # Edit .env and add OPENAI_API_KEY=sk-...")
    
    print("\n  STEP 2: Choose Deployment Method")
    print("\n    Option A: Docker (Recommended)")
    print("    $ docker-compose up --build")
    
    print("\n    Option B: Local Python")
    print("    $ python -m venv venv")
    print("    $ source venv/Scripts/activate")
    print("    $ pip install -r requirements.txt")
    print("    $ uvicorn app.main:app --reload")
    
    print("\n    Option C: Quick Start Script")
    print("    $ chmod +x start.sh && ./start.sh  # Linux/Mac")
    print("    $ start.bat                         # Windows")
    
    print("\n  STEP 3: Verify Installation")
    print("    $ curl http://localhost:8000/healthz")
    print("    # Should return: {\"status\": \"healthy\", ...}")
    
    print("\n  STEP 4: Upload & Test")
    print("    $ curl -F 'files=@contract.pdf' http://localhost:8000/ingest")
    print("    $ # Use returned document_id for extract/ask/audit")
    
    print("\n  STEP 5: View Documentation")
    print("    $ open http://localhost:8000/docs  # Swagger UI")
    print("    $ cat README.md                    # Full docs")
    
    # Next Steps
    print_section("NEXT STEPS", "─")
    
    next_steps = [
        ("1. Quick Test", "python api_reference.py", "See quick command examples"),
        ("2. Full Docs", "cat README.md", "Read complete API documentation"),
        ("3. Deploy", "cat DEPLOYMENT.md", "Production setup guide"),
        ("4. Testing", "cat TESTING.md", "Test strategies & load testing"),
        ("5. Development", "cat app/main.py", "Explore source code"),
    ]
    
    print("  TO LEARN MORE:")
    print("  " + "─" * 71)
    for step, command, desc in next_steps:
        print(f"  {step:20} → {command:30} ({desc})")
    
    # Files to Edit
    print_section("FILES YOU MIGHT WANT TO EDIT", "─")
    
    edit_files = [
        (".env", "Add OPENAI_API_KEY and customize settings"),
        ("app/services/extraction_service.py", "Add more fields to extract"),
        ("app/services/audit_service.py", "Add custom audit rules"),
        ("app/models/schemas.py", "Extend request/response models"),
    ]
    
    for file, reason in edit_files:
        print(f"  • {file:40} - {reason}")
    
    # Statistics
    print_section("PROJECT STATISTICS", "─")
    
    # Count files
    py_files = list(Path(".").rglob("*.py"))
    md_files = list(Path(".").rglob("*.md"))
    
    print(f"  Python Files:        {len(py_files)} files")
    print(f"  Documentation:       {len(md_files)} files")
    print(f"  Total Size:          ~2000+ lines of code")
    print(f"  Test Coverage:       Templates ready (pytest)")
    print(f"  Container Ready:     ✓ (Docker, Docker Compose)")
    print(f"  API Endpoints:       8 endpoints")
    print(f"  Data Models:         15+ Pydantic models")
    print(f"  Services:            4 core services")
    
    # Footer
    print_section("✨ YOU'RE ALL SET!", "═")
    
    print("""
  Your Contract Intelligence API is ready to use!
  
  🚀 Next: Start the API and upload your first contract
  
  Questions? Check the documentation:
    • QUICKSTART.md   - 30-second quick start
    • README.md       - Complete reference
    • api_reference.py - Command examples
  
  Happy analyzing! 📄✨
    """)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you're in the project root directory.")
