from functools import lru_cache

from django.conf import settings

VECTOR_SIZE = 384


@lru_cache(maxsize=1)
def embedding_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(getattr(settings, "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"))


def qdrant_client():
    from qdrant_client import QdrantClient

    url = getattr(settings, "QDRANT_URL", "http://localhost:6333")
    api_key = getattr(settings, "QDRANT_API_KEY", "")
    return QdrantClient(url=url, api_key=api_key or None)


def ensure_collection(client) -> None:
    from qdrant_client import models

    collection = getattr(settings, "QDRANT_COLLECTION", "civora_knowledge")
    names = {item.name for item in client.get_collections().collections}
    if collection not in names:
        client.create_collection(collection_name=collection, vectors_config=models.VectorParams(size=VECTOR_SIZE, distance=models.Distance.COSINE))


def index_chunks(document_id: str, chunks: list[dict]) -> bool:
    from qdrant_client import models

    client = qdrant_client()
    ensure_collection(client)
    collection = getattr(settings, "QDRANT_COLLECTION", "civora_knowledge")
    vectors = embedding_model().encode([item["content"] for item in chunks], normalize_embeddings=True).tolist()
    client.upsert(collection_name=collection, points=models.Batch(ids=[item["id"] for item in chunks], vectors=vectors, payloads=[{**item, "document_id": document_id} for item in chunks]))
    return True


def search_chunks(query: str, limit: int) -> list[dict]:
    client = qdrant_client()
    ensure_collection(client)
    collection = getattr(settings, "QDRANT_COLLECTION", "civora_knowledge")
    vector = embedding_model().encode(query, normalize_embeddings=True).tolist()
    response = client.query_points(collection_name=collection, query=vector, limit=limit, with_payload=True)
    return [{**(point.payload or {}), "relevance": round(float(point.score), 4)} for point in response.points]


def delete_document(document_id: str) -> bool:
    from qdrant_client import models

    client = qdrant_client()
    ensure_collection(client)
    collection = getattr(settings, "QDRANT_COLLECTION", "civora_knowledge")
    client.delete(collection_name=collection, points_selector=models.FilterSelector(filter=models.Filter(must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))])))
    return True
