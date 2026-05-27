from fastapi.testclient import TestClient

from app.main import app


def test_query_endpoint(monkeypatch):
    class FakeService:
        def query(self, q):
            return {
                "answer": "mock answer",
                "sources": [{"text": "ctx", "metadata": {}, "score": 0.9}],
            }

    monkeypatch.setattr("app.routes.get_rag_service", lambda: FakeService())

    client = TestClient(app)
    resp = client.post("/query", json={"query": "what is graph rag"})

    assert resp.status_code == 200
    body = resp.json()
    assert body["answer"] == "mock answer"
    assert len(body["sources"]) == 1


def test_homepage_serves_ui():
    client = TestClient(app)
    resp = client.get("/")

    assert resp.status_code == 200
    assert "Graph RAG Assistant" in resp.text


def test_upload_endpoint(monkeypatch):
    class DummyChunk:
        def __init__(self, text, metadata):
            self.page_content = text
            self.metadata = metadata

    monkeypatch.setattr("app.routes.load_pdf", lambda _: [object(), object()])
    monkeypatch.setattr(
        "app.routes.chunk_documents",
        lambda _: [DummyChunk("a", {"page": 1}), DummyChunk("b", {"page": 2})],
    )
    monkeypatch.setattr("app.routes.store_chunks", lambda chunks: len(chunks))
    monkeypatch.setattr("app.routes.build_graph", lambda chunks: None)

    client = TestClient(app)
    files = {"file": ("sample.pdf", b"%PDF-1.7\n%dummy", "application/pdf")}
    resp = client.post("/upload", files=files)

    assert resp.status_code == 200
    body = resp.json()
    assert body["filename"] == "sample.pdf"
    assert body["pages"] == 2
    assert body["chunks"] == 2


def test_upload_endpoint_qdrant_unavailable(monkeypatch):
    monkeypatch.setattr("app.routes.load_pdf", lambda _: [object()])
    monkeypatch.setattr("app.routes.chunk_documents", lambda _: [object()])
    monkeypatch.setattr(
        "app.routes.store_chunks",
        lambda chunks: (_ for _ in ()).throw(RuntimeError("Qdrant unavailable")),
    )

    client = TestClient(app)
    files = {"file": ("sample.pdf", b"%PDF-1.7\n%dummy", "application/pdf")}
    resp = client.post("/upload", files=files)

    assert resp.status_code == 503
    assert "Qdrant unavailable" in resp.json()["detail"]
