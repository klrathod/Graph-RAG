from services.rag_service import RAGService


class DummyLLMResponse:
    def __init__(self, content):
        self.content = content


class DummyLLM:
    def invoke(self, prompt):
        return DummyLLMResponse("ok")


class FailingLLM:
    def invoke(self, prompt):
        raise RuntimeError("boom")


def test_rag_service_success(monkeypatch):
    monkeypatch.setattr("services.rag_service.get_llm", lambda: DummyLLM())
    monkeypatch.setattr(
        "services.rag_service.hybrid_search",
        lambda q: [{"text": "ctx", "metadata": {}, "score": 1.0}],
    )

    svc = RAGService()
    result = svc.query("question")

    assert result["answer"] == "ok"
    assert len(result["sources"]) == 1


def test_rag_service_llm_failure(monkeypatch):
    monkeypatch.setattr("services.rag_service.get_llm", lambda: FailingLLM())
    monkeypatch.setattr(
        "services.rag_service.hybrid_search",
        lambda q: [{"text": "ctx", "metadata": {}, "score": 1.0}],
    )

    svc = RAGService()
    result = svc.query("question")

    assert "LLM call failed" in result["answer"]
