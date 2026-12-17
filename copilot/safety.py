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
