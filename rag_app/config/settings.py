import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME = "Graph RAG API"
    DEBUG = True

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  

    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    # Ollama
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    # Qdrant
    QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "rag")

    # Neo4j
    NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

settings = Settings()