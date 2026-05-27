from db.qdrant import get_vector_store


def vector_search(query: str, k: int = 5):
    vector_db = get_vector_store()

    results = vector_db.similarity_search(query, k=k)

    return results