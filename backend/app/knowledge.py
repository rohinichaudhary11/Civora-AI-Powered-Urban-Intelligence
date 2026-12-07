from io import BytesIO
from pathlib import Path
from hashlib import sha256
from sqlalchemy import select
from sqlalchemy.orm import Session
from docx import Document as DocxDocument
from .models import KnowledgeChunk, KnowledgeDocument
from .vector_store import index_chunks, search_chunks

def ingest_document(db: Session, title: str, organisation: str, category: str, content: str, source_url: str | None, verification_status: str, page_chunks: list[tuple[int | None, str]] | None = None) -> KnowledgeDocument:
    content_hash = sha256(content.encode("utf-8")).hexdigest()
    existing = db.scalar(select(KnowledgeDocument).where(KnowledgeDocument.content_hash == content_hash))
    if existing: return existing
    document = KnowledgeDocument(title=title, organisation=organisation, category=category, source_url=source_url, verification_status=verification_status, is_synthetic=False, content_hash=content_hash)
    db.add(document); db.flush()
    if page_chunks is None:
        words = content.split(); page_chunks = [(None, " ".join(words[index:index + 140])) for index in range(0, len(words), 120)]
    chunk_rows = [KnowledgeChunk(document_id=document.id, chunk_index=index, content=chunk, page_number=page) for index, (page, chunk) in enumerate(page_chunks) if chunk.strip()]
    db.add_all(chunk_rows)
    db.commit(); db.refresh(document)
    try: index_chunks(document.id, [{"id": row.id, "chunk_id": row.id, "content": row.content, "title": document.title, "source_url": document.source_url, "page_number": row.page_number, "organisation": document.organisation, "verification_status": document.verification_status} for row in chunk_rows])
    except Exception: pass
    return document

def extract_upload(filename: str, payload: bytes) -> tuple[str, list[tuple[int | None, str]]]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        content = payload.decode("utf-8", errors="replace")
        return content, [(None, content)]
    if suffix == ".pdf":
        import fitz
        pdf = fitz.open(stream=payload, filetype="pdf")
        pages = [(index + 1, page.get_text()) for index, page in enumerate(pdf)]
        return "\n".join(text for _, text in pages), pages
    if suffix == ".docx":
        document = DocxDocument(BytesIO(payload)); content = "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
        return content, [(None, content)]
    raise ValueError("Supported document types are PDF, DOCX, and TXT")

def reindex_document(db: Session, document_id: str) -> bool:
    document = db.get(KnowledgeDocument, document_id)
    if document is None: raise ValueError("Knowledge document not found")
    rows = list(db.scalars(select(KnowledgeChunk).where(KnowledgeChunk.document_id == document_id).order_by(KnowledgeChunk.chunk_index)).all())
    if not rows: raise ValueError("Knowledge document has no chunks")
    return index_chunks(document.id, [{"id": row.id, "chunk_id": row.id, "content": row.content, "title": document.title, "source_url": document.source_url, "page_number": row.page_number, "organisation": document.organisation, "verification_status": document.verification_status} for row in rows])

def search_knowledge(db: Session, query: str, limit: int) -> list[dict]:
    try:
        semantic = search_chunks(query, limit)
        if semantic: return [{**item, "excerpt": item.get("content", "")[:500], "retrieval_method": "qdrant-semantic"} for item in semantic]
    except Exception: pass
    rows = list(db.execute(select(
        KnowledgeChunk.id.label("chunk_id"),
        KnowledgeChunk.content.label("content"),
        KnowledgeChunk.page_number.label("page_number"),
        KnowledgeDocument.id.label("document_id"),
        KnowledgeDocument.title.label("title"),
        KnowledgeDocument.organisation.label("organisation"),
        KnowledgeDocument.category.label("category"),
        KnowledgeDocument.source_url.label("source_url"),
        KnowledgeDocument.verification_status.label("verification_status"),
    ).join(KnowledgeDocument, KnowledgeDocument.id == KnowledgeChunk.document_id)).mappings().all())
    if not rows: return []
    from sklearn.feature_extraction.text import TfidfVectorizer
    contents = [row["content"] for row in rows]
    matrix = TfidfVectorizer(stop_words="english").fit_transform(contents + [query])
    scores = (matrix[:-1] @ matrix[-1].T).toarray().ravel()
    ranked = scores.argsort()[::-1][:limit]
    return [{"document_id": rows[index]["document_id"], "title": rows[index]["title"], "organisation": rows[index]["organisation"], "category": rows[index]["category"], "source_url": rows[index]["source_url"], "verification_status": rows[index]["verification_status"], "chunk_id": rows[index]["chunk_id"], "page_number": rows[index]["page_number"], "excerpt": rows[index]["content"][:500], "relevance": round(float(scores[index]), 4), "retrieval_method": "tfidf-fallback"} for index in ranked if scores[index] > 0]
