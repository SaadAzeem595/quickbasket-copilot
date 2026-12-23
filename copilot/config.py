"""Configuration and model factory for QuickBasket Support Copilot."""

import math
import os
import sys
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pinecone import Index
    from copilot.rag import DocumentIndex

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import RunnableWithFallbacks
from langchain_core.rate_limiters import InMemoryRateLimiter


class _ConfigurationError(ValueError):
    """A settings error safe to display on the terminal."""


def store_today() -> str:
    """Return the configured STORE_TODAY date string (default: 2026-12-21)."""
    load_dotenv()
    return os.getenv("STORE_TODAY", "2026-12-21").strip() or "2026-12-21"


def get_embeddings(*, timeout: float | None = None) -> Embeddings:
    """Use the same embedding space for help pages and customer questions."""
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    load_dotenv()
    key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not key:
        raise _ConfigurationError("Set GOOGLE_API_KEY for help search.")
    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001", output_dimensionality=768, google_api_key=key,
        **({"client_args": {"timeout": timeout}} if timeout is not None else {}),
    )


def get_pinecone(*, timeout: float | None = None) -> "Index | DocumentIndex":
    """Open only an explicitly configured, compatible existing index."""
    from pinecone import Pinecone

    load_dotenv()
    key = (os.getenv("PINECONE_API_KEY") or os.getenv("Pinecone_API_KEY", "")).strip()
    name = os.getenv("PINECONE_INDEX", "").strip() or os.getenv("PINECONE_INDEX_NAME", "").strip()
    if not key or not name:
        raise _ConfigurationError("Set PINECONE_API_KEY and PINECONE_INDEX.")
    pc = Pinecone(api_key=key, **({"timeout": timeout} if timeout is not None else {}))
    info = pc.describe_index(name)
    if info.dimension != 768 or info.metric != "cosine" or not info.status.ready:
        raise _ConfigurationError("Expected a ready 768-dimensional cosine Pinecone index.")
    if info.schema is not None:
        from copilot.rag import DocumentIndex

        field = info.schema.fields.get("embedding")
        if getattr(field, "dimension", None) != 768 or field.metric != "cosine":
            raise _ConfigurationError("Expected a 768-dimensional cosine embedding field.")
        return DocumentIndex(pc.Index(host=info.host))
    return pc.Index(host=info.host)


def get_min_score() -> float:
    load_dotenv()
    try:
        score = float(os.getenv("MIN_SCORE", ""))
    except ValueError:
        score = math.nan
    if not -1 <= score <= 1:
        raise _ConfigurationError("Set MIN_SCORE to a calibrated cosine score between -1 and 1.")
    return score


def get_help_namespace() -> str:
    """Read the configured help namespace without requiring ingestion settings."""
    load_dotenv()
    namespace = os.getenv("PINECONE_NAMESPACE", "").strip()
    if not namespace:
        raise _ConfigurationError("Set PINECONE_NAMESPACE for the help index.")
    return namespace


def index_settings() -> tuple[Path, str, int]:
    load_dotenv()
    folder = os.getenv("HELP_DIR", "").strip()
    if not folder:
        raise _ConfigurationError("Set HELP_DIR and PINECONE_NAMESPACE for the help index.")
    namespace = get_help_namespace()
    try:
        overlap = int(os.getenv("CHUNK_OVERLAP", ""))
    except ValueError:
        raise _ConfigurationError("Set CHUNK_OVERLAP in characters.") from None
    if not 0 < overlap < 800:
        raise _ConfigurationError("CHUNK_OVERLAP must be between 1 and 799.")
    return Path(folder), namespace, overlap


def check_rag() -> None:
    size = len(get_embeddings().embed_query("Delivery fees"))
    if size != 768:
        raise _ConfigurationError("Expected a 768-dimensional embedding.")
    with closing(get_pinecone()) as client:
        client.describe_index_stats()
    print(f"Embedding dimensions: {size}. Pinecone connected.")


def get_model(*, timeout: float | None = None) -> BaseChatModel | RunnableWithFallbacks:
    """Create and return the configured chat model with rate limiting and retries.

    Does not set temperature so Gemini 3 models keep their default.
    """
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    model_name = os.getenv("MODEL", "").strip()

    primary = None
    if os.getenv("GROQ_API_KEY", "").strip():
        name = os.getenv("GROQ_MODEL", "").strip() or "openai/gpt-oss-20b"
        primary = init_chat_model(
            "groq:" + name.removeprefix("groq:"), timeout=min(10, timeout or 10), max_retries=0,
            reasoning_effort="low" if "gpt-oss" in name else None,
        )
        if not api_key or not model_name:
            return primary

    if not api_key:
        raise _ConfigurationError(
            "GOOGLE_API_KEY is missing. Set GOOGLE_API_KEY in your environment or .env."
        )
    if not model_name:
        raise _ConfigurationError(
            "MODEL is missing. Set MODEL in your environment or .env."
        )

    try:
        rpm = float(os.getenv("REQUESTS_PER_MINUTE", "6"))
    except ValueError:
        rpm = 6.0
    if not math.isfinite(rpm) or rpm <= 0:
        rpm = 6.0

    rate_limiter = InMemoryRateLimiter(
        requests_per_second=rpm / 60.0,
        check_every_n_seconds=0.1,
        # Prevent idle time from accumulating a burst of requests.
        max_bucket_size=1,
    )

    gemini = init_chat_model(
        model_name,
        rate_limiter=rate_limiter,
        max_retries=3,
        **({"timeout": timeout} if timeout is not None else {}),
    )
    return primary.with_fallbacks([gemini]) if primary is not None else gemini


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["rag"]:
            check_rag()
            sys.exit(0)
        model = get_model()
        response = model.invoke("Say hello in one short sentence.")
        metadata = response.response_metadata
        print("Responding model:", metadata.get("model_name") or metadata.get("model", "unknown"))
        print(response.content)
    except _ConfigurationError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
    except Exception:
        # Provider errors can contain private request details.
        if sys.argv[1:] == ["rag"]:
            sys.exit("RAG check failed. Check Gemini and Pinecone access.")
        print("Model check failed. Check credentials, model access and connectivity.", file=sys.stderr)
        sys.exit(1)
