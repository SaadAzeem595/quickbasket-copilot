"""Configuration and model factory for QuickBasket Support Copilot."""

import os
import sys
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.rate_limiters import InMemoryRateLimiter


def store_today() -> str:
    """Return the configured STORE_TODAY date string (default: 2026-12-21)."""
    load_dotenv()
    return os.getenv("STORE_TODAY", "2026-12-21").strip() or "2026-12-21"


def get_model() -> BaseChatModel:
    """Create and return the configured chat model with rate limiting and retries.

    Does not set temperature so Gemini 3 models keep their default.
    """
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    model_name = os.getenv("MODEL", "").strip()

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. Copy .env.example to .env and add your free Gemini API key."
        )
    if not model_name:
        raise ValueError(
            "MODEL is missing. Set MODEL in .env (e.g. MODEL=google_genai:gemini-3.1-flash-lite)."
        )

    rpm_raw = os.getenv("REQUESTS_PER_MINUTE", "6").strip()
    try:
        rpm = float(rpm_raw)
        if rpm <= 0:
            rpm = 6.0
    except ValueError:
        rpm = 6.0

    rate_limiter = InMemoryRateLimiter(
        requests_per_second=rpm / 60.0,
        check_every_n_seconds=0.1,
        max_bucket_size=max(1, int(rpm)),
    )

    return init_chat_model(
        model_name,
        rate_limiter=rate_limiter,
        max_retries=3,
    )


if __name__ == "__main__":
    try:
        model = get_model()
        response = model.invoke("Say hello in one short sentence.")
        print(response.content)
    except Exception as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        sys.exit(1)
