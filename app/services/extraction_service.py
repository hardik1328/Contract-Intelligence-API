import json
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.config import settings
try:
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import PromptTemplate
except Exception:
    # In mock_mode or when langchain libs not available, we'll fallback to mocks
    ChatOpenAI = None
    PromptTemplate = None
from app.models.schemas import ExtractedFields, Signatory


class ExtractionService:
    """Extracts structured fields from contract text"""
    
    def __init__(self, openai_api_key: str):
        # Use mock mode when explicitly enabled or when no API key provided
        self.mock = settings.mock_mode or not bool(openai_api_key)
        if not self.mock and ChatOpenAI is not None:
            self.llm = ChatOpenAI(
                openai_api_key=openai_api_key,
                model="gpt-3.5-turbo",
                temperature=0
            )
        else:
            self.llm = None
    
    def extract_fields(self, document_id: str, text: str) -> ExtractedFields:
        """Extract structured fields from contract text"""
        
        extraction_prompt = PromptTemplate.from_template("""
Extract the following fields from this contract. Return ONLY valid JSON, no markdown:

Contract Text:
{text}

Return a JSON object with these exact fields:
{{
    "parties": ["party1", "party2"],
    "effective_date": "YYYY-MM-DD or description",
    "term": "duration description",
    "governing_law": "jurisdiction",
    "payment_terms": "terms description",
    "termination": "termination conditions",
    "auto_renewal": true/false,
    "confidentiality": "confidentiality terms or null",
    "indemnity": "indemnity terms or null",
    "liability_cap": {{"amount": 0, "currency": "USD"}} or null,
    "signatories": [{{"name": "Name", "title": "Title"}}],
    "confidence": 0.0 to 1.0
}}

If a field is not found, use null. Be conservative with confidence scores.
""")
        
        try:
            if self.mock:
                # Return a deterministic mock extraction to allow testing without OpenAI
                signatories = [Signatory(name="Mock Signatory", title="Signer")]
                return ExtractedFields(
                    document_id=document_id,
                    parties=["Party A", "Party B"],
                    effective_date=None,
                    term=None,
                    governing_law=None,
                    payment_terms=None,
                    termination=None,
                    auto_renewal=False,
                    confidentiality=None,
                    indemnity=None,
                    liability_cap=None,
                    signatories=signatories,
                    extraction_confidence=0.5
                )

            # Truncate text to avoid token limits
            text_truncated = text[:4000] if len(text) > 4000 else text
            
            response = self.llm.invoke(
                extraction_prompt.format(text=text_truncated)
            )
            
            # Clean response - remove markdown code blocks if present
            content = response.content.strip()
            if content.startswith("```"):
                content = content[content.find("{"): content.rfind("}") + 1]
            
            data = json.loads(content)
            
            # Convert to ExtractedFields
            liability_cap = None
            if data.get("liability_cap"):
                liability_cap = {
                    "amount": float(data["liability_cap"].get("amount", 0)),
                    "currency": str(data["liability_cap"].get("currency", "USD"))
                }
            
            signatories = [
                Signatory(name=s.get("name", ""), title=s.get("title"))
                for s in data.get("signatories", [])
            ]
            
            return ExtractedFields(
                document_id=document_id,
                parties=data.get("parties", []),
                effective_date=data.get("effective_date"),
                term=data.get("term"),
                governing_law=data.get("governing_law"),
                payment_terms=data.get("payment_terms"),
                termination=data.get("termination"),
                auto_renewal=data.get("auto_renewal"),
                confidentiality=data.get("confidentiality"),
                indemnity=data.get("indemnity"),
                liability_cap=liability_cap,
                signatories=signatories,
                extraction_confidence=data.get("confidence", 0.7)
            )
        
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse extraction response: {str(e)}")
        except Exception as e:
            raise ValueError(f"Extraction failed: {str(e)}")
