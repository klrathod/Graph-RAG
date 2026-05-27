from llm.llm import get_llm
from retrieval.hybrid_retriever import hybrid_search


class RAGService:
    def __init__(self):
        self.llm = get_llm()

    def build_prompt(self, context, question):
        """
        Create final prompt for LLM
        """

        context_text = "\n\n".join([
            item["text"] for item in context
        ])

        prompt = f"""
You are an AI assistant for answering questions using provided context.

Context:
{context_text}

Question:
{question}

Instructions:
- Answer ONLY from the context
- Be concise and accurate
- If not found, say "Not found in context"

Answer:
"""
        return prompt

    def query(self, question: str):
        """
        Main pipeline
        """

        # 1. Retrieve
        context = hybrid_search(question)

        # 2. Build prompt
        prompt = self.build_prompt(context, question)

        # 3. LLM call
        try:
            response = self.llm.invoke(prompt)
            answer = getattr(response, "content", str(response))
        except Exception as exc:  # pragma: no cover - external LLM
            answer = f"LLM call failed: {exc}"

        return {
            "answer": answer,
            "sources": context[:5]  # return top sources
        }