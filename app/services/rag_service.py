from typing import List, Optional
from app.config import settings
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_openai import ChatOpenAI, OpenAIEmbeddings
    from langchain_core.prompts import PromptTemplate
    try:
        from langchain_community.vectorstores import Chroma
    except ImportError:
        from langchain.vectorstores import Chroma
except Exception:
    # If langchain components aren't available, we'll use mock behavior
    RecursiveCharacterTextSplitter = None
    ChatOpenAI = None
    OpenAIEmbeddings = None
    PromptTemplate = None
    Chroma = None
from app.models.schemas import AskResponse, CitationSpan


class RAGService:
    """RAG-based question answering over contracts"""
    
    def __init__(self, openai_api_key: str):
        self.openai_api_key = openai_api_key
        self.mock = settings.mock_mode or not bool(openai_api_key)
        if not self.mock and ChatOpenAI is not None and OpenAIEmbeddings is not None:
            self.llm = ChatOpenAI(
                openai_api_key=openai_api_key,
                model="gpt-3.5-turbo",
                temperature=0.3
            )
            self.embeddings = OpenAIEmbeddings(openai_api_key=openai_api_key)
            self.vectorstore = None
        else:
            self.llm = None
            self.embeddings = None
            self.vectorstore = None

        # Always keep texts for mock-mode retrieval
        self.doc_texts = {}  # Map of doc_id to full text
    
    def add_documents(self, documents: dict):
        """
        Add documents to RAG store
        documents: {doc_id: text}
        """
        self.doc_texts.update(documents)
        
        # Prepare texts with metadata
        texts = []
        metadatas = []
        for doc_id, text in documents.items():
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap
            )
            chunks = splitter.split_text(text)
            
            for i, chunk in enumerate(chunks):
                texts.append(chunk)
                metadatas.append({
                    "document_id": doc_id,
                    "chunk_id": i,
                    "chunk_size": len(chunk)
                })
        
        # If vectorstore is available (non-mock), persist
        if not self.mock and Chroma is not None and self.embeddings is not None:
            if self.vectorstore is None:
                self.vectorstore = Chroma.from_texts(
                    texts,
                    self.embeddings,
                    metadatas=metadatas,
                    persist_directory=settings.vectorstore_dir
                )
            else:
                self.vectorstore.add_texts(texts, metadatas=metadatas)
    
    def answer_question(self, question: str, document_ids: Optional[List[str]] = None) -> AskResponse:
        """Answer a question grounded in uploaded documents"""
        
        # Mock-mode: simple local retrieval from stored texts
        if self.mock or self.vectorstore is None:
            # If no documents available, error
            if not self.doc_texts:
                raise ValueError("No documents loaded. Ingest PDFs first.")

            # Filter documents if requested
            candidates = {k: v for k, v in self.doc_texts.items() if (not document_ids or k in document_ids)}

            # Basic keyword search: find documents that contain words from the question
            q_words = [w.lower() for w in question.split() if len(w) > 3]
            matched = []
            for doc_id, txt in candidates.items():
                score = 0.0
                lower = txt.lower()
                for w in q_words:
                    if w in lower:
                        score += 1.0
                if score > 0:
                    matched.append((doc_id, score))

            # Build a simple answer
            if not matched:
                answer_text = "This information is not available in the provided contracts."
                citations = []
                confidence = 0.0
            else:
                matched.sort(key=lambda x: x[1], reverse=True)
                top_doc = matched[0][0]
                snippet = self.doc_texts[top_doc][:400]
                answer_text = f"Found possible answer in document {top_doc}: {snippet[:200]}..."
                citations = [CitationSpan(document_id=top_doc, page=None, char_start=0, char_end=min(500, len(snippet)), text=snippet[:200] + "...")]
                confidence = min(1.0, matched[0][1] / max(1.0, len(q_words)))

            return AskResponse(
                answer=answer_text,
                citations=citations,
                confidence=confidence
            )

        # Non-mock path would use vectorstore + LLM; not reached when mock is enabled
        raise NotImplementedError("Non-mock RAG answer not implemented in this runtime build")
