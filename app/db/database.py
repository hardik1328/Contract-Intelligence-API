from sqlalchemy import create_engine, Column, String, DateTime, Integer, Float, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./contracts.db")

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, index=True)
    filename = Column(String, index=True)
    filepath = Column(String)
    file_size = Column(Integer)
    page_count = Column(Integer)
    raw_text = Column(Text)
    upload_date = Column(DateTime, default=datetime.utcnow, index=True)
    status = Column(String, default="processing")  # processing, completed, error
    error_message = Column(String, nullable=True)


class ExtractionCache(Base):
    __tablename__ = "extraction_cache"
    
    id = Column(String, primary_key=True, index=True)
    document_id = Column(String, index=True)
    parties = Column(JSON)
    effective_date = Column(String, nullable=True)
    term = Column(String, nullable=True)
    governing_law = Column(String, nullable=True)
    payment_terms = Column(String, nullable=True)
    termination = Column(String, nullable=True)
    auto_renewal = Column(Boolean, nullable=True)
    confidentiality = Column(String, nullable=True)
    indemnity = Column(String, nullable=True)
    liability_cap = Column(JSON, nullable=True)
    signatories = Column(JSON)
    confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditResult(Base):
    __tablename__ = "audit_results"
    
    id = Column(String, primary_key=True, index=True)
    document_id = Column(String, index=True)
    findings = Column(JSON)
    risk_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
