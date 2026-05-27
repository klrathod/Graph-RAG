from config.settings import settings


def get_embeddings():
    """
    Returns embedding model based on provider
    """

    if settings.LLM_PROVIDER == "ollama":
        try:
            from langchain_ollama import OllamaEmbeddings
        except ImportError as exc:
            raise RuntimeError(
                "Missing dependency 'langchain-ollama'. Install project requirements."
            ) from exc

        return OllamaEmbeddings(
            model="nomic-embed-text",
            base_url=settings.OLLAMA_BASE_URL
        )

    elif settings.LLM_PROVIDER == "openai":
        try:
            from langchain_openai import OpenAIEmbeddings
        except ImportError as exc:
            raise RuntimeError(
                "Missing dependency 'langchain-openai'. Install project requirements."
            ) from exc

        return OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=settings.OPENAI_API_KEY
        )

    else:
        raise ValueError("Invalid LLM_PROVIDER")