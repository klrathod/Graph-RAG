from db.qdrant import get_vector_store

db = get_vector_store()

docs = [
    {"page_content": "Graph RAG connects vector search with knowledge graphs"},
    {"page_content": "Qdrant is a fast vector database"}
]

db.add_texts([d["page_content"] for d in docs])

results = db.similarity_search("What is Graph RAG?", k=2)

for r in results:
    print(r.page_content)