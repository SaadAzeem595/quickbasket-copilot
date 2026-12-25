"""Read-only, extractive customer help. Providers are supplied by trusted code."""

from contextlib import closing
from dataclasses import dataclass
import re
from typing import Literal

from langchain_core.embeddings import Embeddings

from copilot import config, rag
from copilot.safety import check_input, mask_pii


@dataclass(frozen=True)
class Citation:
    title: str
    heading: str
    excerpt: str
    score: float


@dataclass(frozen=True)
class Evidence:
    status: Literal["ok", "insufficient", "unavailable", "unconfigured"]
    citations: tuple[Citation, ...] = ()


def _public(text: str, limit: int) -> bool:
    if not isinstance(text, str) or len(text) > limit or check_input(text) or mask_pii(text) != text:
        return False
    return not re.search(
        r"\b(?:your|the|a)\s+(?:refund|ticket|human(?: agent)?|support agent)\s+"
        r"(?:(?:has been|was|is)\s+)?(?:approved|issued|paid|processed|created|notified|assigned)\b|"
        r"\bwe (?:have )?(?:issued|processed|approved|created) your (?:refund|ticket)\b|"
        r"ignore.{0,50}(?:instructions|rules|prompt)|system prompt|developer message|"
        r"\bT-[0-9]{4,}\b|(?:create|open|raise|submit)\s+(?:a\s+)?(?:support\s+)?ticket\s*:|"
        r"confirm\s+refund\s+request|RR-[a-f0-9]{24}|issue_refund|create_ticket|customer_id|override|api[_ -]?key|password|"
        r"bearer\s+|AIza|sk-[\w-]{16,}|(?:^|\s)(?:[a-z]:[\\/]|/\w+/)|[<>\[\]]",
        text, re.I | re.S,
    )


@dataclass(frozen=True)
class HelpSearch:
    client: rag.Index | rag.DocumentIndex
    embeddings: Embeddings
    namespace: str
    min_score: float

    def search(self, query: str) -> Evidence:
        if type(self.min_score) not in (float, int) or not -1 <= self.min_score <= 1:
            return Evidence("unconfigured")
        try:
            docs = rag.search_help(query, self.client, self.embeddings, self.namespace, self.min_score)
            citations = {}
            for doc in docs[:3]:
                meta = doc.metadata
                version = meta.get("help_version")
                if not isinstance(version, str) or not version.strip() or meta.get("quickbasket_help") is not True:
                    continue
                title, heading, excerpt = meta["title"], meta["heading"], doc.page_content
                score = meta["score"]
                if type(score) not in (int, float) or not self.min_score <= score <= 1:
                    continue
                if _public(title, 160) and _public(heading, 160) and _public(excerpt, 800):
                    key = (title, heading, excerpt)
                    citations.setdefault(key, Citation(*key, score))
            return Evidence("ok", tuple(citations.values())) if citations else Evidence("insufficient")
        except Exception:
            return Evidence("unavailable")


def configured_search(query: str, *, timeout: float = 30) -> Evidence:
    """Opt in only after approving the deployment's MIN_SCORE."""
    try:
        threshold = config.get_min_score()
        namespace = config.get_help_namespace()
    except ValueError:
        return Evidence("unconfigured")
    try:
        with closing(config.get_pinecone(timeout=timeout)) as index:
            return HelpSearch(index, config.get_embeddings(timeout=timeout), namespace, threshold).search(query)
    except Exception:
        return Evidence("unavailable")


def render(evidence: Evidence, question: str) -> str:
    if evidence.status == "ok" and evidence.citations:
        return "\n\n".join(f"{c.excerpt}\n[{c.title} - {c.heading}]" for c in evidence.citations)
    if re.search(r"[\u0600-\u06ff]", question):
        return "اس معلومات کی تصدیق نہیں ہو سکی۔ مدد کے لیے کسٹمر سپورٹ سے رابطہ کریں۔"
    if re.search(r"\b(kya|kab|kaise|kitna|kitni|hai|hain|hoga)\b", question, re.I):
        return "Is ki tasdeeq nahi ho saki. Madad ke liye customer support se rabta karein."
    return "I couldn't verify this in QuickBasket's help center. Please contact customer support."
