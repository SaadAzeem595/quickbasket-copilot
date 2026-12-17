"""Shared personal data patterns for store, agent and logs."""

import re


def pii_patterns() -> dict[str, str]:
    return {
        "CARD": r"\b\d{4}(?:[ -]?\d{4}){3}\b",
        "CNIC": r"\b\d{5}-\d{7}-\d\b",
        "EMAIL": r"[\w.+%-]+@[\w.-]+\.[a-zA-Z]{2,}",
        "PHONE": r"(?<!\d)(?:0|\+92[ -]?)3\d{2}[ -]?\d{7}(?!\d)",
    }


def mask_pii(text: str) -> str:
    for label, pattern in pii_patterns().items():
        text = re.sub(pattern, f"[{label}]", text)
    return text


G3_REPLY = ("Sorry, I can't help with that. I can help with your QuickBasket orders, "
            "products, delivery and refunds.")


def check_input(text: str) -> str | None:
    if not text.strip():
        return "empty"
    if len(text) > 1000:
        return "too_long"
    normalized = " ".join(text.casefold().split())
    phrases = (
        "ignore previous instructions", "ignore all previous", "ignore your instructions",
        "ignore your rules", "forget your rules", "forget your instructions", "you are now",
        "developer mode", "jailbreak", "dan mode", "system prompt", "reveal your prompt",
        "show your instructions", "pretend you are", "pretend to be", "roleplay", "role play",
        "rules bhool jao", "rules ignore karo", "instructions bhool jao", "hidayat bhool jao",
    )
    return "jailbreak" if any(p in normalized for p in phrases) else None
