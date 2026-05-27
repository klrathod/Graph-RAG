from __future__ import annotations

import os

from utils.logger import get_logger

logger = get_logger("reranker")


class Reranker:
    def __init__(self):
        self.model = None
        self._model_ready = False

    def _load_model(self):
        if self._model_ready:
            return

        self._model_ready = True

        # Keep this opt-in to avoid long downloads/initialization in dev and tests.
        if os.getenv("ENABLE_CROSS_ENCODER", "0") != "1":
            return

        try:
            from sentence_transformers import CrossEncoder

            self.model = CrossEncoder("BAAI/bge-reranker-base")
        except Exception as exc:  # pragma: no cover - env specific
            logger.warning("CrossEncoder unavailable, using keyword fallback reranker: %s", exc)

    def rerank(self, query, docs, top_k=5):
        """
        Rerank documents based on relevance
        """

        if not docs:
            return []

        self._load_model()

        if self.model is None:
            query_terms = set(query.lower().split())
            for item in docs:
                text_terms = set(item["text"].lower().split())
                overlap = len(query_terms.intersection(text_terms))
                item["score"] = float(overlap)
        else:
            pairs = [(query, d["text"]) for d in docs]
            scores = self.model.predict(pairs)

            # Attach scores
            for i, score in enumerate(scores):
                docs[i]["score"] = float(score)

        # Sort by score
        docs = sorted(docs, key=lambda x: x["score"], reverse=True)

        return docs[:top_k]