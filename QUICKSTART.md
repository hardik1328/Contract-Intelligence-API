# Quick Start Guide

## ⚡ 30 Second Start

```bash
# 1. Navigate to project
cd contract_intelligence_api

# 2. Copy environment
cp .env.example .env

# 3. Edit .env and add your OpenAI key
# OPENAI_API_KEY=sk-...

# 4. Start with Docker
docker-compose up

# 5. Test
curl http://localhost:8000/healthz
```

Access API at: **http://localhost:8000**

---

## 🖥️ Installation Options

### Option A: Docker (Recommended)

**Requirements**: Docker & Docker Compose

```bash
docker-compose up --build
```

**Access**:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/healthz

### Option B: Local Python

**Requirements**: Python 3.11+

```bash
# Windows
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env
uvicorn app.main:app --reload

# Mac/Linux
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env
uvicorn app.main:app --reload
```

### Option C: Quick Start Script

**Windows**:
```bash
start.bat
```

**Mac/Linux**:
```bash
chmod +x start.sh
./start.sh
```

---

## ✅ Verify Installation

### 1. Health Check
```bash
curl http://localhost:8000/healthz
```

Expected response:
```json
{"status":"healthy","version":"1.0.0","timestamp":"2024-12-07T..."}
```

### 2. View Documentation
Open browser: **http://localhost:8000/docs**

You should see Swagger UI with all endpoints.

### 3. Check Metrics
```bash
curl http://localhost:8000/metrics
```

---

## 📤 Upload Your First PDF

### Using cURL
```bash
curl -X POST -F "files=@your_contract.pdf" \
  http://localhost:8000/ingest
```

### Using Browser
1. Open http://localhost:8000/docs
2. Find POST /ingest endpoint
3. Click "Try it out"
4. Upload PDF file
5. Execute

### Response
```json
{
  "document_ids": ["doc_abc123_1701234567"],
  "count": 1,
  "timestamp": "2024-12-07T12:34:56Z"
}
```

**Save the document_id for next steps!**

---

## 🔧 Extract Fields

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"document_ids": ["doc_abc123_1701234567"]}'
```

This returns:
- Parties involved
- Effective date
- Contract term
- Payment terms
- Governing law
- Auto-renewal status
- Liability caps
- And more...

---

## ❓ Ask Questions

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "document_ids": ["doc_abc123_1701234567"],
    "question": "What is the payment term?"
  }'
```

Response includes:
- Answer based on contract text
- Citations with exact locations
- Confidence score

---

## ⚠️ Audit for Risks

```bash
curl -X POST http://localhost:8000/audit \
  -H "Content-Type: application/json" \
  -d '{"document_ids": ["doc_abc123_1701234567"]}'
```

Detects:
- ✗ Auto-renewal with <30 days notice
- ✗ Unlimited liability
- ✗ Broad indemnification
- ✗ Unfair termination rights
- ✗ Vague payment terms

Each finding includes recommended fixes.

---

## 🐛 Troubleshooting

### "Connection refused"
**Problem**: API not running

**Solution**:
```bash
docker-compose up
# OR
uvicorn app.main:app --reload
```

### "503 Service Unavailable"
**Problem**: OPENAI_API_KEY not set

**Solution**:
```bash
# Edit .env
OPENAI_API_KEY=sk-your-actual-key-here

# Restart
docker-compose restart
```

### "404 Document not found"
**Problem**: Wrong document_id

**Solution**:
```bash
# Upload a new file
curl -X POST -F "files=@contract.pdf" \
  http://localhost:8000/ingest

# Copy document_id from response
# Use that ID in extract/ask/audit
```

### "413 Payload too large"
**Problem**: PDF file > 50MB

**Solution**:
```bash
# Edit .env
MAX_UPLOAD_SIZE_MB=100

# Restart
docker-compose restart
```

### "Slow processing"
**Problem**: Large documents taking long

**Solution**:
```bash
# Reduce chunk size in .env
CHUNK_SIZE=500

# Restart
docker-compose restart
```

---

## 📚 Using Sample Contracts

### Generate Samples
```bash
python generate_samples.py
```

Creates example contracts in `sample_contracts/` directory.

### Download Real PDFs
1. [NDA Template](https://www.rocketlawyer.com/templates/nondisclosure-agreement)
2. [MSA Template](https://www.hubspot.com/free-templates/master-service-agreement)
3. [License Agreement](https://www.apache.org/licenses/LICENSE-2.0)

### Convert to PDF
- Online: https://smallpdf.com/txt-to-pdf
- Command: `libreoffice file.docx --headless --convert-to pdf`

---

## 📖 Full Documentation

- **README.md** - Complete API reference
- **DEPLOYMENT.md** - Production setup
- **TESTING.md** - Test strategies
- **COMPLETION.md** - Implementation details
- **api_reference.py** - Quick command reference

---

## 🎯 Next Steps

### For Testing
```bash
# View quick reference
python api_reference.py

# Run test suite
pytest tests/

# Load test
pip install locust
locust -f locustfile.py
```

### For Production
```bash
# See DEPLOYMENT.md for:
# - Authentication setup
# - HTTPS configuration
# - Database migration
# - Kubernetes deployment
# - AWS deployment
# - Monitoring setup
```

### For Development
```bash
# Add more contract types
# Customize field extraction
# Add custom audit rules
# Integrate with your systems

# See source code:
# app/main.py - API endpoints
# app/services/*.py - Core logic
```

---

## 🆘 Getting Help

### Check the Logs
```bash
# Docker
docker-compose logs -f api

# Local
# Check terminal output where uvicorn is running
```

### Review Docs
- API Docs: http://localhost:8000/docs
- README: README.md (in project root)
- Troubleshooting: TESTING.md

### Common Questions

**Q: Where are uploaded PDFs stored?**
A: `./uploads/` directory (mounted in Docker)

**Q: Where is data stored?**
A: `./contracts.db` (SQLite) and `./vectorstore/` (ChromaDB)

**Q: Can I use my own LLM?**
A: Currently uses OpenAI. See DEPLOYMENT.md for custom LLM integration.

**Q: How do I scale this?**
A: Switch to PostgreSQL + Redis. See DEPLOYMENT.md for details.

**Q: Can I add more fields to extract?**
A: Yes! Edit `app/services/extraction_service.py`

**Q: Can I add custom audit rules?**
A: Yes! Edit `app/services/audit_service.py`

---

## 🚀 You're Ready!

Your Contract Intelligence API is ready to use.

**Next**: Upload a contract and ask it questions!

```bash
# 1. Upload
curl -X POST -F "files=@contract.pdf" http://localhost:8000/ingest

# 2. Extract
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"document_ids": ["YOUR_DOC_ID"]}'

# 3. Ask
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"document_ids": ["YOUR_DOC_ID"], "question": "What is the term?"}'

# 4. Audit
curl -X POST http://localhost:8000/audit \
  -H "Content-Type: application/json" \
  -d '{"document_ids": ["YOUR_DOC_ID"]}'
```

---

**Happy analyzing! 📄✨**
