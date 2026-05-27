from db.qdrant import get_vector_store


def store_chunks(chunks):
    """
    Store chunks in vector DB
    """

    try:
        vector_db = get_vector_store()

        texts = [chunk.page_content for chunk in chunks]
        metadatas = [chunk.metadata for chunk in chunks]

        vector_db.add_texts(
            texts=texts,
            metadatas=metadatas
        )

        return len(texts)
    except Exception as exc:
        raise RuntimeError(
            "Could not store vectors in Qdrant. Ensure Qdrant is running on "
            "QDRANT_URL (default: http://localhost:6333)."
        ) from exc