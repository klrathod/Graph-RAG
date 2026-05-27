from retrieval.vector_retriever import vector_search
from retrieval.graph_retriever import graph_search
from retrieval.reranker import Reranker

# Lazy init to avoid heavy model startup during module import.
reranker = None


def _get_reranker():
    global reranker
    if reranker is None:
        reranker = Reranker()
    return reranker


def hybrid_search(query: str, top_k: int = 5):
    """
    Hybrid retrieval:
    - Vector search (semantic)
    - Graph search (relationships)
    - Reranking (relevance)
    """

    # 1. Retrieve
    vector_results = vector_search(query, k=10)
    graph_results = graph_search(query, limit=10)

    context = []

    # 2. Add vector results
    for doc in vector_results:
        context.append({
            "text": doc.page_content,
            "metadata": doc.metadata,
            "source": "vector"
        })

    # 3. Add graph results
    for g in graph_results:
        context.append({
            "text": f"Relevant info from page {g.get('page')} in document {g.get('doc')}",
            "metadata": g,
            "source": "graph"
        })

    # 4. Deduplicate (important)
    seen = set()
    unique_context = []

    for item in context:
        key = item["text"][:100]  # simple dedup key

        if key not in seen:
            seen.add(key)
            unique_context.append(item)

    # 5. Rerank
    if len(unique_context) > 0:
        reranked = _get_reranker().rerank(query, unique_context, top_k=top_k)
    else:
        reranked = []

    # 6. Ensure score exists
    for item in reranked:
        if "score" not in item:
            item["score"] = None

    return reranked