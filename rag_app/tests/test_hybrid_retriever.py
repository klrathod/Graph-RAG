from retrieval.hybrid_retriever import hybrid_search


class DummyDoc:
    def __init__(self, page_content, metadata=None):
        self.page_content = page_content
        self.metadata = metadata or {}


class DummyReranker:
    def rerank(self, query, docs, top_k=5):
        for i, d in enumerate(docs):
            d["score"] = float(100 - i)
        return docs[:top_k]


def test_hybrid_search_merges_and_scores(monkeypatch):
    monkeypatch.setattr(
        "retrieval.hybrid_retriever.vector_search",
        lambda query, k=10: [DummyDoc("vector text", {"page": 1})],
    )
    monkeypatch.setattr(
        "retrieval.hybrid_retriever.graph_search",
        lambda query, limit=10: [{"page": 2, "doc": "d1"}],
    )
    monkeypatch.setattr("retrieval.hybrid_retriever.reranker", DummyReranker())

    out = hybrid_search("graph rag", top_k=5)

    assert len(out) == 2
    assert all("score" in item for item in out)
    assert any(item["source"] == "vector" for item in out)
    assert any(item["source"] == "graph" for item in out)
