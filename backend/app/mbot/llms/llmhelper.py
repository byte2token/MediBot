
import os
from functools import lru_cache
from langchain_groq import ChatGroq


@lru_cache(maxsize=1)
def _get_llm():
    """Initialised once per process — ChatGroq is a stateless HTTP client."""
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0")),
    )
