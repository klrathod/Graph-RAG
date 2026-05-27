from types import SimpleNamespace

from ingestion.chunker import chunk_documents


def test_chunk_documents_adds_metadata_ids():
    docs = [
        SimpleNamespace(page_content="A" * 1200, metadata={"source": "doc1.pdf", "page": 1})
    ]

    chunks = chunk_documents(docs)

    assert len(chunks) >= 2
    for idx, chunk in enumerate(chunks):
        assert chunk.metadata["doc_id"] == "doc1.pdf"
        assert chunk.metadata["chunk_id"] == idx
