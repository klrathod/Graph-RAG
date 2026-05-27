from config.settings import settings


def get_llm():
    if settings.LLM_PROVIDER == "ollama":
        try:
            from langchain_ollama import ChatOllama
        except ImportError as exc:
            raise RuntimeError(
                "Missing dependency 'langchain-ollama'. Install project requirements."
            ) from exc

        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.2
        )

    elif settings.LLM_PROVIDER == "openai":
        try:
            from langchain_openai import ChatOpenAI
        except ImportError as exc:
            raise RuntimeError(
                "Missing dependency 'langchain-openai'. Install project requirements."
            ) from exc

        return ChatOpenAI(
            model="gpt-4o-mini",
            api_key=settings.OPENAI_API_KEY,
            temperature=0.2
        )

    else:
        raise ValueError("Invalid LLM_PROVIDER")