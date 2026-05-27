from config.settings import settings
from llm.embeddings import get_embeddings


def get_qdrant_client():
    try:
        from qdrant_client import QdrantClient
    except ImportError as exc:
        raise RuntimeError(
            "Missing dependency 'qdrant-client'. Install project requirements."
        ) from exc

    return QdrantClient(
        url=settings.QDRANT_URL,
        check_compatibility=False,
        timeout=10,
    )


def _ensure_collection(client, embeddings):
    collection_name = settings.QDRANT_COLLECTION

    try:
        client.get_collection(collection_name=collection_name)
        return
    except Exception:
        pass

    try:
        from qdrant_client.models import Distance, VectorParams
    except ImportError as exc:
        raise RuntimeError(
            "Missing qdrant-client collection models. Reinstall dependencies."
        ) from exc

    try:
        dim = len(embeddings.embed_query("dimension probe"))
    except Exception as exc:
        raise RuntimeError(
            "Could not determine embedding dimension. Ensure your embedding provider is running."
        ) from exc

    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
    )


def get_vector_store():
    try:
        from langchain_qdrant import QdrantVectorStore
    except ImportError as exc:
        raise RuntimeError(
            "Missing dependency 'langchain-qdrant'. Install project requirements."
        ) from exc

    client = get_qdrant_client()
    embeddings = get_embeddings()
    _ensure_collection(client, embeddings)

    return QdrantVectorStore(
        client=client,
        collection_name=settings.QDRANT_COLLECTION,
        embedding=embeddings,
    )