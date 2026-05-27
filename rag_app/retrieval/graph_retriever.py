from db.neo4j import neo4j_db
from utils.logger import get_logger

logger = get_logger("graph_retriever")


def graph_search(query: str, limit: int = 5):
    """
    Simple graph search using entity matching
    """

    try:
        result = neo4j_db.query("""
            MATCH (e:Entity)-[:MENTIONED_IN]->(p)
            WHERE toLower(e.name) CONTAINS toLower($query)
            RETURN p.number AS page, p.doc_id AS doc
            LIMIT $limit
        """, {
            "query": query,
            "limit": limit
        })
    except Exception as exc:  # pragma: no cover - external DB
        logger.warning("Graph search failed: %s", exc)
        return []

    return result or []