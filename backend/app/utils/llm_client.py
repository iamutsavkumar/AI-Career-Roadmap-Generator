"""
Provider-agnostic LLM client for the AI Career Coach (Phase 14).

Uses LangChain's chat model abstraction so the same calling code works
against either OpenAI or Gemini -- both expose the same `.invoke(messages)`
interface via `langchain_openai.ChatOpenAI` and
`langchain_google_genai.ChatGoogleGenerativeAI`. The active provider is
selected by `settings.LLM_PROVIDER` ("openai" | "gemini").

If the selected provider's API key isn't configured, `get_chat_model()`
raises a clear, actionable LLMNotConfiguredError rather than crashing with
an SDK-level authentication error deep in a request handler.
"""

import logging

from app.config import settings
from app.utils.exceptions import AppException

logger = logging.getLogger(__name__)

_chat_model = None


class LLMNotConfiguredError(AppException):
    def __init__(self, provider: str):
        super().__init__(
            f"The AI Career Coach is not configured: no API key is set for the "
            f"selected provider ('{provider}'). Set OPENAI_API_KEY or GEMINI_API_KEY "
            f"(matching LLM_PROVIDER) in the environment to enable this feature.",
            status_code=503,
        )


class LLMProviderError(AppException):
    def __init__(self, message: str):
        super().__init__(f"The AI Career Coach encountered an error: {message}", status_code=502)


def _build_chat_model():
    provider = settings.LLM_PROVIDER.lower().strip()

    if provider == "openai":
        if not settings.OPENAI_API_KEY:
            raise LLMNotConfiguredError("openai")
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.6,
        )

    elif provider == "gemini":
        if not settings.GEMINI_API_KEY:
            raise LLMNotConfiguredError("gemini")
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.6,
        )

    else:
        raise AppException(
            f"Unsupported LLM_PROVIDER '{provider}'. Must be 'openai' or 'gemini'.",
            status_code=500,
        )


def get_chat_model():
    """
    Return the cached chat model instance, building it on first use.
    Raises LLMNotConfiguredError if the selected provider's API key is missing.
    Does NOT cache a failed (missing-key) attempt, so fixing the env var and
    restarting recovers without a stale failure.
    """
    global _chat_model

    if _chat_model is None:
        _chat_model = _build_chat_model()  # raises if misconfigured; not cached on failure

    return _chat_model


def is_llm_configured() -> bool:
    """Check configuration without raising, for surfacing a friendly status elsewhere (e.g. health checks)."""
    provider = settings.LLM_PROVIDER.lower().strip()
    if provider == "openai":
        return bool(settings.OPENAI_API_KEY)
    elif provider == "gemini":
        return bool(settings.GEMINI_API_KEY)
    return False
