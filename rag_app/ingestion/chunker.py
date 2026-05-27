from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_documents(documents):
    """
    Split documents into chunks while preserving metadata
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    # Add doc_id if not present
    for i, chunk in enumerate(chunks):
        chunk.metadata["doc_id"] = chunk.metadata.get("source", "unknown")
        chunk.metadata["chunk_id"] = i

    return chunks