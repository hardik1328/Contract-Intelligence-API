from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class IngestRequest(BaseModel):
    """Request for PDF ingestion"""
    pass


class IngestResponse(BaseModel):
    """Response from PDF ingestion"""
    document_ids: List[str]
    count: int
    timestamp: datetime


class DocumentMetadata(BaseModel):
    """Metadata for an ingested document"""
    document_id: str
    filename: str
    upload_date: datetime
    file_size: int
    page_count: int
    status: str  # processing, completed, error


class Signatory(BaseModel):
    """Signatory information"""
    name: str
    title: Optional[str] = None


class ExtractedFields(BaseModel):
    """Extracted structured fields from contract"""
    document_id: str
    parties: List[str]
    effective_date: Optional[str] = None
    term: Optional[str] = None
    governing_law: Optional[str] = None
    payment_terms: Optional[str] = None
    termination: Optional[str] = None
    auto_renewal: Optional[bool] = None
    confidentiality: Optional[str] = None
    indemnity: Optional[str] = None
    liability_cap: Optional[Dict[str, Any]] = None  # {amount: float, currency: str}
    signatories: List[Signatory] = []
    extraction_confidence: Optional[float] = None


class AskRequest(BaseModel):
    """Question answering request"""
    document_ids: List[str]
    question: str


class CitationSpan(BaseModel):
    """Citation reference in the document"""
    document_id: str
    page: Optional[int] = None
    char_start: int
    char_end: int
    text: str


class AskResponse(BaseModel):
    """Response from question answering"""
    answer: str
    citations: List[CitationSpan]
    confidence: Optional[float] = None


class RiskFinding(BaseModel):
    """Risk finding from clause audit"""
    clause_type: str
    severity: str  # critical, high, medium, low
    description: str
    evidence: List[CitationSpan]
    recommendation: str


class AuditRequest(BaseModel):
    """Clause risk audit request"""
    document_ids: List[str]


class AuditResponse(BaseModel):
    """Response from clause risk audit"""
    findings: List[RiskFinding]
    total_risk_score: float  # 0-100
    timestamp: datetime


class WebhookEvent(BaseModel):
    """Webhook event"""
    event_type: str
    document_id: Optional[str] = None
    status: str
    timestamp: datetime
    data: Dict[str, Any] = {}


class HealthzResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime


class MetricsResponse(BaseModel):
    """Metrics response"""
    documents_ingested: int
    total_extractions: int
    total_questions: int
    total_audits: int
    avg_processing_time_ms: float
    uptime_seconds: float
