from backend.config import settings


def get_llm(role: str):
    """Return a ChatOpenAI instance for the given role, or None in mock mode."""
    if settings.mock_llm:
        return None

    from langchain_openai import ChatOpenAI

    model_map = {
        "quant": settings.model_quant,
        "qualitative": settings.model_qualitative,
        "bull": settings.model_bull,
        "bear": settings.model_bear,
        "judge": settings.model_judge,
    }
    return ChatOpenAI(
        model=model_map.get(role, "gpt-4o"),
        openai_api_key=settings.openai_api_key,
        temperature=0.2,
    )
