"""Help-center retrieval for the customer assistant."""

from langchain_core.documents import Document


def select_chunks(
    matches: list[tuple[Document, float]], min_score: float
) -> list[Document]:
    """Keep the three strongest qualifying chunks with their source metadata."""
    eligible = [(doc, score) for doc, score in matches if score >= min_score]
    eligible.sort(key=lambda match: match[1], reverse=True)
    return [doc for doc, _ in eligible[:3]]
