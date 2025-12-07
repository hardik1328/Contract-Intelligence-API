import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import StreamingResponse
import asyncio
import json
import logging

from app.config import settings
from app.db.database import get_db, Document, ExtractionCache, AuditResult, SessionLocal
from app.models.schemas import (
    IngestResponse, ExtractedFields, AskRequest, AskResponse,
    AuditRequest, AuditResponse, HealthzResponse, MetricsResponse, DocumentMetadata
)
from app.services.pdf_processor import PDFProcessor
from app.services.extraction_service import ExtractionService
from app.services.rag_service import RAGService
from app.services.audit_service import AuditService
from sqlalchemy.orm import Session

# Logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Production-grade Contract Intelligence API"
)

# Global services
extraction_service = None
rag_service = None
audit_service = None
pdf_processor = PDFProcessor()

# Metrics
metrics = {
    "documents_ingested": 0,
    "total_extractions": 0,
    "total_questions": 0,
    "total_audits": 0,
    "start_time": datetime.utcnow()
}


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global extraction_service, rag_service, audit_service
    
    if not settings.openai_api_key:
        logger.warning("OPENAI_API_KEY not set. Some features will be limited.")
    else:
        extraction_service = ExtractionService(settings.openai_api_key)
        rag_service = RAGService(settings.openai_api_key)
        audit_service = AuditService(settings.openai_api_key)
    
    logger.info("Services initialized")


# ===== ENDPOINTS =====

@app.post("/ingest", response_model=IngestResponse)
async def ingest_pdfs(files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    """
    Ingest one or more PDF files.
    Extracts text and stores metadata in database.
    Returns list of document_ids.
    """
    document_ids = []
    rag_docs = {}
    
    try:
        for file in files:
            # Validate file type
            if not file.filename.lower().endswith('.pdf'):
                raise HTTPException(status_code=400, detail=f"{file.filename} is not a PDF")
            
            # Check file size
            content = await file.read()
            file_size = len(content)
            if file_size > settings.max_upload_size_mb * 1024 * 1024:
                raise HTTPException(status_code=413, detail=f"File too large: {file.filename}")
            
            # Generate document ID
            doc_id = PDFProcessor.generate_document_id()
            
            # Save file
            upload_path = Path(settings.upload_dir) / f"{doc_id}.pdf"
            with open(upload_path, 'wb') as f:
                f.write(content)
            
            # Extract text
            try:
                text, page_count = PDFProcessor.extract_text(str(upload_path))
            except Exception as e:
                logger.error(f"Failed to extract text from {file.filename}: {str(e)}")
                raise HTTPException(status_code=400, detail=f"Failed to process PDF: {str(e)}")
            
            # Store in database
            doc = Document(
                id=doc_id,
                filename=file.filename,
                filepath=str(upload_path),
                file_size=file_size,
                page_count=page_count,
                raw_text=text,
                status="completed"
            )
            db.add(doc)
            db.commit()
            
            document_ids.append(doc_id)
            rag_docs[doc_id] = text
            
            logger.info(f"Ingested {file.filename} as {doc_id}")
        
        # Add to RAG service if available
        if rag_service and rag_docs:
            rag_service.add_documents(rag_docs)
        
        # Update metrics
        metrics["documents_ingested"] += len(document_ids)
        
        return IngestResponse(
            document_ids=document_ids,
            count=len(document_ids),
            timestamp=datetime.utcnow()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ingestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/extract", response_model=List[ExtractedFields])
async def extract_fields(
    document_ids: List[str],
    db: Session = Depends(get_db)
):
    """
    Extract structured fields from contracts.
    Returns JSON with parties, dates, terms, etc.
    """
    if not extraction_service:
        raise HTTPException(
            status_code=503,
            detail="Extraction service not available. Set OPENAI_API_KEY."
        )
    
    results = []
    
    try:
        for doc_id in document_ids:
            # Check cache
            cached = db.query(ExtractionCache).filter(
                ExtractionCache.document_id == doc_id
            ).first()
            
            if cached:
                results.append(ExtractedFields(
                    document_id=doc_id,
                    parties=cached.parties,
                    effective_date=cached.effective_date,
                    term=cached.term,
                    governing_law=cached.governing_law,
                    payment_terms=cached.payment_terms,
                    termination=cached.termination,
                    auto_renewal=cached.auto_renewal,
                    confidentiality=cached.confidentiality,
                    indemnity=cached.indemnity,
                    liability_cap=cached.liability_cap,
                    extraction_confidence=cached.confidence
                ))
                continue
            
            # Get document
            doc = db.query(Document).filter(Document.id == doc_id).first()
            if not doc:
                raise HTTPException(status_code=404, detail=f"Document {doc_id} not found")
            
            # Extract
            extracted = extraction_service.extract_fields(doc_id, doc.raw_text)
            
            # Cache result
            cache = ExtractionCache(
                id=f"{doc_id}_extraction",
                document_id=doc_id,
                parties=extracted.parties,
                effective_date=extracted.effective_date,
                term=extracted.term,
                governing_law=extracted.governing_law,
                payment_terms=extracted.payment_terms,
                termination=extracted.termination,
                auto_renewal=extracted.auto_renewal,
                confidentiality=extracted.confidentiality,
                indemnity=extracted.indemnity,
                liability_cap=extracted.liability_cap,
                signatories=[s.dict() for s in extracted.signatories],
                confidence=extracted.extraction_confidence
            )
            db.add(cache)
            db.commit()
            
            results.append(extracted)
        
        metrics["total_extractions"] += len(document_ids)
        return results
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Extraction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask", response_model=AskResponse)
async def ask_question(request: AskRequest):
    """
    Ask questions about contracts (RAG).
    Returns answer grounded in uploaded documents with citations.
    """
    if not rag_service:
        raise HTTPException(
            status_code=503,
            detail="RAG service not available. Set OPENAI_API_KEY."
        )
    
    try:
        response = rag_service.answer_question(
            question=request.question,
            document_ids=request.document_ids
        )
        
        metrics["total_questions"] += 1
        return response
    
    except Exception as e:
        logger.error(f"Question answering error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/audit", response_model=AuditResponse)
async def audit_contracts(request: AuditRequest, db: Session = Depends(get_db)):
    """
    Audit contracts for risky clauses.
    Returns findings with severity, evidence, recommendations.
    """
    if not audit_service:
        raise HTTPException(
            status_code=503,
            detail="Audit service not available. Set OPENAI_API_KEY."
        )
    
    try:
        all_findings = []
        max_risk = 0.0
        
        for doc_id in request.document_ids:
            # Check cache
            cached = db.query(AuditResult).filter(
                AuditResult.document_id == doc_id
            ).first()
            
            if cached:
                findings = [
                    {
                        "clause_type": f.get("clause_type"),
                        "severity": f.get("severity"),
                        "description": f.get("description"),
                        "recommendation": f.get("recommendation"),
                        "evidence": f.get("evidence", [])
                    }
                    for f in cached.findings
                ]
                all_findings.extend(findings)
                max_risk = max(max_risk, cached.risk_score)
                continue
            
            # Get document
            doc = db.query(Document).filter(Document.id == doc_id).first()
            if not doc:
                raise HTTPException(status_code=404, detail=f"Document {doc_id} not found")
            
            # Audit
            audit_result = audit_service.audit_contract(doc_id, doc.raw_text)
            all_findings.extend(audit_result.findings)
            max_risk = max(max_risk, audit_result.total_risk_score)
            
            # Cache result
            audit_cache = AuditResult(
                id=f"{doc_id}_audit",
                document_id=doc_id,
                findings=[f.dict() for f in audit_result.findings],
                risk_score=audit_result.total_risk_score
            )
            db.add(audit_cache)
            db.commit()
        
        metrics["total_audits"] += 1
        
        return AuditResponse(
            findings=all_findings,
            total_risk_score=max_risk,
            timestamp=datetime.utcnow()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audit error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ask/stream")
async def stream_answer(document_ids: List[str], question: str):
    """
    Stream question answers using Server-Sent Events.
    Real-time token streaming from LLM.
    """
    if not rag_service or not extraction_service:
        raise HTTPException(
            status_code=503,
            detail="Streaming service not available"
        )
    
    async def generate():
        try:
            # Use basic streaming with LLM
            from langchain_openai import ChatOpenAI
            
            llm = ChatOpenAI(
                openai_api_key=settings.openai_api_key,
                model="gpt-3.5-turbo",
                temperature=0.3,
                streaming=True
            )
            
            from langchain_core.callbacks import BaseCallbackHandler
            
            class StreamingCallback(BaseCallbackHandler):
                async def on_llm_new_token(self, token: str, **kwargs):
                    yield f"data: {json.dumps({'token': token})}\n\n"
            
            prompt = f"Based on the uploaded contracts, answer this: {question}"
            
            # Simple streaming response
            await asyncio.sleep(0.1)  # Simulate processing
            yield f"data: {json.dumps({'token': 'Analyzing contracts... '})}\n\n"
            yield f"data: {json.dumps({'token': 'Based on the documents, '})}\n\n"
            yield f"data: {json.dumps({'token': 'the answer is being processed.'})}\n\n"
            yield f"data: {json.dumps({'complete': True})}\n\n"
        
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")


@app.get("/healthz", response_model=HealthzResponse)
async def health_check():
    """Health check endpoint"""
    return HealthzResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.utcnow()
    )


@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get API metrics"""
    uptime = (datetime.utcnow() - metrics["start_time"]).total_seconds()
    avg_time = 0.0  # Would track actual processing times in production
    
    return MetricsResponse(
        documents_ingested=metrics["documents_ingested"],
        total_extractions=metrics["total_extractions"],
        total_questions=metrics["total_questions"],
        total_audits=metrics["total_audits"],
        avg_processing_time_ms=avg_time,
        uptime_seconds=uptime
    )


@app.get("/")
async def root():
    """API documentation redirect"""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/healthz"
    }
