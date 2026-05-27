from __future__ import annotations

from typing import Any

from config.settings import settings
from utils.logger import get_logger

logger = get_logger("neo4j")


class Neo4jDB:
	def __init__(self) -> None:
		self._driver = None
		self._disabled_reason = None

		try:
			from neo4j import GraphDatabase  # type: ignore

			self._driver = GraphDatabase.driver(
				settings.NEO4J_URI,
				auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD),
			)
		except Exception as exc:  # pragma: no cover - env specific
			self._disabled_reason = str(exc)
			logger.warning("Neo4j disabled: %s", exc)

	def query(self, cypher: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
		if not self._driver:
			return []

		with self._driver.session() as session:
			result = session.run(cypher, params or {})
			return [record.data() for record in result]

	def close(self) -> None:
		if self._driver:
			self._driver.close()


neo4j_db = Neo4jDB()
