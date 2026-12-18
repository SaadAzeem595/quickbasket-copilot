"""Configuration and model factory for QuickBasket Support Copilot."""

import math
import os
import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.rate_limiters import InMemoryRateLimiter


class _ConfigurationError(ValueError):
    """A settings error safe to display on the terminal."""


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
    except _ConfigurationError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
    except Exception:
        # Provider errors can contain private request details.
        print("Model check failed. Check credentials, model access and connectivity.", file=sys.stderr)
        sys.exit(1)
