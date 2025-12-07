import json
import re
from typing import List, Dict, Any
from app.config import settings
try:
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import PromptTemplate
except Exception:
    ChatOpenAI = None
    PromptTemplate = None
from app.models.schemas import AuditResponse, RiskFinding, CitationSpan
from datetime import datetime


class AuditService:
    """Audits contracts for risky clauses"""
    
    def __init__(self, openai_api_key: str):
        self.mock = settings.mock_mode or not bool(openai_api_key)
        if not self.mock and ChatOpenAI is not None:
            self.llm = ChatOpenAI(
                openai_api_key=openai_api_key,
                model="gpt-3.5-turbo",
                temperature=0
            )
        else:
            self.llm = None
    
    def audit_contract(self, document_id: str, text: str) -> AuditResponse:
        """Audit contract for risky clauses"""
        
        audit_prompt = PromptTemplate.from_template("""
Analyze this contract for risky or problematic clauses. Return ONLY valid JSON:

Contract Text:
{text}

Return a JSON object:
{{
    "findings": [
        {{
            "clause_type": "auto-renewal",
            "severity": "critical|high|medium|low",
            "description": "what's risky",
            "char_start": 0,
            "char_end": 100,
            "recommendation": "what to fix"
        }}
    ],
    "risk_score": 0.0
}}

Check for:
1. Auto-renewal with <30 days notice (critical)
2. Unlimited liability caps (high)
3. Broad indemnification (high)
4. One-sided termination rights (medium)
5. Vague payment terms (medium)
6. IP ownership ambiguity (medium)
7. Excessive confidentiality periods (low)
""")
        
        try:
            if self.mock:
                # Simple heuristic mock: look for keywords and return basic findings
                findings: List[RiskFinding] = []
                lower = text.lower()
                if "auto-renew" in lower or "auto renew" in lower:
                    findings.append(RiskFinding(clause_type="auto-renewal", severity="high", description="Auto-renewal clause detected", evidence=[CitationSpan(document_id=document_id, page=None, char_start=0, char_end=100, text=text[:100])], recommendation="Add opt-out or short notice"))
                if "liability" in lower and ("unlimited" in lower or "no cap" in lower):
                    findings.append(RiskFinding(clause_type="liability", severity="high", description="Possible unlimited liability", evidence=[CitationSpan(document_id=document_id, page=None, char_start=0, char_end=100, text=text[:100])], recommendation="Add liability cap"))

                risk_score = self.calculate_risk_score(findings)
                return AuditResponse(findings=findings, total_risk_score=risk_score, timestamp=datetime.utcnow())

            # Non-mock flow (requires OpenAI) - not invoked in mock mode
            text_truncated = text[:6000] if len(text) > 6000 else text
            response = self.llm.invoke(audit_prompt.format(text=text_truncated))
            content = response.content.strip()
            if content.startswith("```"):
                content = content[content.find("{"): content.rfind("}") + 1]
            data = json.loads(content)
            findings = []
            for finding in data.get("findings", []):
                citations = [CitationSpan(
                    document_id=document_id,
                    page=None,
                    char_start=finding.get("char_start", 0),
                    char_end=finding.get("char_end", 100),
                    text=text[finding.get("char_start", 0):finding.get("char_end", 100)]
                )]
                findings.append(RiskFinding(
                    clause_type=finding.get("clause_type", "unknown"),
                    severity=finding.get("severity", "medium"),
                    description=finding.get("description", ""),
                    evidence=citations,
                    recommendation=finding.get("recommendation", "")
                ))
            return AuditResponse(findings=findings, total_risk_score=data.get("risk_score", 0.0), timestamp=datetime.utcnow())
        
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse audit response: {str(e)}")
        except Exception as e:
            raise ValueError(f"Audit failed: {str(e)}")
    
    def calculate_risk_score(self, findings: List[RiskFinding]) -> float:
        """Calculate overall risk score from findings"""
        
        severity_weights = {
            "critical": 25,
            "high": 15,
            "medium": 8,
            "low": 2
        }
        
        score = 0.0
        for finding in findings:
            score += severity_weights.get(finding.severity, 0)
        
        return min(100.0, score)  # Cap at 100
