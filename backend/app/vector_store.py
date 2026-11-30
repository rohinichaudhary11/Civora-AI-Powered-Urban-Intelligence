from functools import lru_cache
from .config import settings

VECTOR_SIZE = 384

@lru_cache(maxsize=1)
def embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embedding_model)

def qdrant_client():
    from qdrant_client import QdrantClient
    kwargs = {"url": settings.qdrant_url}
    if settings.qdrant_api_key: kwargs["api_key"] = settings.qdrant_api_key
    return QdrantClient(**kwargs)

def ensure_collection(client) -> None:
    from qdrant_client import models
    names = {item.name for item in client.get_collections().collections}
    if settings.qdrant_collection not in names:
        client.create_collection(collection_name=settings.qdrant_collection, vectors_config=models.VectorParams(size=VECTOR_SIZE, distance=models.Distance.COSINE))

def index_chunks(document_id: str, chunks: list[dict]) -> bool:
    from qdrant_client import models
    client = qdrant_client(); ensure_collection(client)
    vectors = embedding_model().encode([item["content"] for item in chunks], normalize_embeddings=True).tolist()
    client.upsert(collection_name=settings.qdrant_collection, points=models.Batch(ids=[item["id"] for item in chunks], vectors=vectors, payloads=[{**item, "document_id": document_id} for item in chunks]))
    return True

def search_chunks(query: str, limit: int) -> list[dict]:
    client = qdrant_client(); ensure_collection(client)
    vector = embedding_model().encode(query, normalize_embeddings=True).tolist()
    response = client.query_points(collection_name=settings.qdrant_collection, query=vector, limit=limit, score_threshold=settings.semantic_similarity_threshold, with_payload=True)
    return [{**(point.payload or {}), "relevance": round(float(point.score), 4)} for point in response.points]

def delete_document(document_id: str) -> bool:
    from qdrant_client import models
    client = qdrant_client(); ensure_collection(client)
    client.delete(collection_name=settings.qdrant_collection, points_selector=models.FilterSelector(filter=models.Filter(must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))])))
    return True
