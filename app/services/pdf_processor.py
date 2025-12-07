import pypdf
from pathlib import Path
import os
from typing import Tuple, List
import uuid
from datetime import datetime


class PDFProcessor:
    """Handles PDF text extraction"""
    
    @staticmethod
    def extract_text(filepath: str) -> Tuple[str, int]:
        """
        Extract text from PDF file
        Returns: (text, page_count)
        """
        try:
            text = ""
            with open(filepath, 'rb') as f:
                pdf_reader = pypdf.PdfReader(f)
                page_count = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            return text, page_count
        except Exception as e:
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")
    
    @staticmethod
    def get_file_size(filepath: str) -> int:
        """Get file size in bytes"""
        return os.path.getsize(filepath)
    
    @staticmethod
    def generate_document_id() -> str:
        """Generate unique document ID"""
        return f"doc_{uuid.uuid4().hex[:12]}_{int(datetime.utcnow().timestamp())}"
