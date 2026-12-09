from hashlib import sha256

from django.db import transaction
from sklearn.feature_extraction.text import TfidfVectorizer

from services.rag.document import extract_upload
from services.rag.vector_store import delete_document as delete_vector_document
from services.rag.vector_store import index_chunks, search_chunks
from apps.knowledge_base.models import KnowledgeChunk, KnowledgeDocument


def ingest_document(title, organisation, category, content, source_url=None, verification_status="Unverified", page_chunks=None):
    content_hash = sha256(content.encode("utf-8")).hexdigest()
    existing = KnowledgeDocument.objects.filter(content_hash=content_hash).first()
    if existing:
        return existing
    if page_chunks is None:
        words = content.split()
        page_chunks = [(None, " ".join(words[index:index + 140])) for index in range(0, len(words), 120)]
    with transaction.atomic():
        document = KnowledgeDocument.objects.create(id=str(__import__("uuid").uuid4()), title=title, organisation=organisation, category=category, source_url=source_url, verification_status=verification_status, content_hash=content_hash, is_synthetic=False)
        chunks = [KnowledgeChunk.objects.create(id=str(__import__("uuid").uuid4()), document=document, chunk_index=index, content=chunk, page_number=page) for index, (page, chunk) in enumerate(page_chunks) if chunk.strip()]
    try:
        index_chunks(str(document.id), [_payload(document, row) for row in chunks])
    except Exception:
        pass
    return document


def _payload(document, chunk):
    return {"id": str(chunk.id), "chunk_id": str(chunk.id), "content": chunk.content, "title": document.title, "source_url": document.source_url, "page_number": chunk.page_number, "organisation": document.organisation, "verification_status": document.verification_status}


def reindex_document(document_id):
    document = KnowledgeDocument.objects.filter(id=document_id).first()
    if document is None:
        raise ValueError("Knowledge document not found")
    chunks = list(document.chunks.order_by("chunk_index"))
    if not chunks:
        raise ValueError("Knowledge document has no chunks")
    return index_chunks(str(document.id), [_payload(document, row) for row in chunks])


def search_knowledge(query, limit=5):
    try:
        semantic = search_chunks(query, limit)
        if semantic:
            return [{**item, "excerpt": item.get("content", "")[:500], "retrieval_method": "qdrant-semantic"} for item in semantic]
    except Exception:
        pass
    rows = list(KnowledgeChunk.objects.select_related("document").all())
    if not rows:
        return []
    contents = [row.content for row in rows]
    matrix = TfidfVectorizer(stop_words="english").fit_transform(contents + [query])
    scores = (matrix[:-1] @ matrix[-1].T).toarray().ravel()
    ranked = scores.argsort()[::-1][:limit]
    return [{"document_id": str(rows[index].document_id), "title": rows[index].document.title, "organisation": rows[index].document.organisation, "category": rows[index].document.category, "source_url": rows[index].document.source_url, "verification_status": rows[index].document.verification_status, "chunk_id": str(rows[index].id), "page_number": rows[index].page_number, "excerpt": rows[index].content[:500], "relevance": round(float(scores[index]), 4), "retrieval_method": "tfidf-fallback"} for index in ranked if scores[index] > 0]


def delete_document(document):
    try:
        delete_vector_document(str(document.id))
    except Exception:
        pass
    document.delete()
