from db.neo4j import neo4j_db


def extract_entities(text: str):
    """
    Simple entity extraction (replace later with LLM/spaCy)
    """
    words = text.split()
    return list(set(words[:5]))  # simple placeholder


def build_graph(chunks):
    """
    Build graph from chunks
    """

    for chunk in chunks:
        text = chunk.page_content
        metadata = chunk.metadata

        page = metadata.get("page", -1)
        doc_id = metadata.get("doc_id", "unknown")

        entities = extract_entities(text)

        for entity in entities:
            neo4j_db.query("""
                MERGE (e:Entity {name: $entity})
                MERGE (p:Page {number: $page, doc_id: $doc})
                MERGE (d:Document {id: $doc})

                MERGE (p)-[:BELONGS_TO]->(d)
                MERGE (e)-[:MENTIONED_IN]->(p)
            """, {
                "entity": entity,
                "page": page,
                "doc": doc_id
            })