"""Help-center retrieval for the customer assistant."""

from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from pinecone import Index, Document as Record
from typing import NamedTuple
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from time import monotonic, sleep


class _Row(NamedTuple):
    metadata: dict


class _Rows(NamedTuple):
    vectors: dict[str, _Row]


class DocumentIndex:
    """Expose the same help operations for Pinecone schema-based indexes."""

    def __init__(self, index: Index) -> None:
        self.index = index

    def close(self) -> None:
        self.index.close()

    def describe_index_stats(self) -> object:
        return self.index.describe_index_stats()

    @staticmethod
    def _metadata(record: Record) -> dict:
        return {k: v for k, v in record.to_dict().items()
                if not k.startswith("_") and k != "embedding"}

    def fetch(self, ids: list[str], namespace: str) -> _Rows:
        docs = self.index.documents.fetch(ids=ids, namespace=namespace).documents
        rows = {k: _Row(self._metadata(doc)) for k, doc in docs.items()}
        return _Rows(rows)

    def upsert(self, vectors: list[dict], namespace: str) -> None:
        docs = [{"_id": v["id"], "embedding": v["values"], **v["metadata"]} for v in vectors]
        self.index.documents.upsert(documents=docs, namespace=namespace)

    def delete(self, filter: dict, namespace: str) -> None:
        self.index.documents.delete(filter=filter, namespace=namespace)

    def query(self, vector: list[float], top_k: int, namespace: str, filter: dict,
              include_metadata: bool) -> dict:
        result = self.index.documents.search(
            namespace=namespace, top_k=top_k, filter=filter,
            score_by=[{"type": "dense_vector", "field": "embedding", "values": vector}],
            include_fields=["text", "file", "title", "heading", "quickbasket_help", "help_version"],
        )
        return {"matches": [{"metadata": self._metadata(doc), "score": doc.score}
                            for doc in result.matches]}


def load_chunks(folder: Path, overlap: int) -> list[Document]:
    """Read only help Markdown, keeping the deepest heading on each chunk."""
    if not 0 < overlap < 800:
        raise ValueError("Chunk overlap must be between 1 and 799.")
    headers = [("#" * depth, str(depth)) for depth in range(1, 7)]
    markdown = MarkdownHeaderTextSplitter(headers_to_split_on=headers)
    # Whole paragraphs can exceed the overlap budget. Use character units
    # within each section and keep whitespace at chunk boundaries.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800, chunk_overlap=overlap, separators=[""], strip_whitespace=False
    )
    chunks = []
    for path in sorted(folder.rglob("*.md")):
        for section in markdown.split_text(path.read_text(encoding="utf-8-sig")):
            levels = section.metadata
            title = levels.get("1", path.stem)
            heading = levels[max(levels)] if levels else title
            section.metadata = {
                "file": path.relative_to(folder).as_posix(),
                "title": title,
                "heading": heading,
            }
            chunks.extend(splitter.split_documents([section]))
    if not chunks:
        raise ValueError("No help content found. Check the Markdown directory.")
    return chunks


# The first chunk keeps its original ID and publishes the searchable version.
_FIRST_CHUNK = str(uuid5(NAMESPACE_URL, "quickbasket/help/0"))


def _wait_visible(client: Index | DocumentIndex, namespace: str, ids: list[str], version: str) -> None:
    """Bound eventual-consistency waits and fail closed on incomplete writes."""
    deadline = monotonic() + 60
    while True:
        rows = client.fetch(ids=ids, namespace=namespace).vectors
        if all(i in rows and rows[i].metadata.get("help_version") == version for i in ids):
            return
        if monotonic() >= deadline:
            raise RuntimeError("Incomplete help index. Retry the rebuild.")
        sleep(1)


def rebuild_index(
    client: Index | DocumentIndex, embeddings: Embeddings, namespace: str, folder: Path, overlap: int
) -> int:
    """Stage the remaining chunks, publish the first chunk last, then prune."""
    chunks = load_chunks(folder, overlap)
    current = client.fetch(ids=[_FIRST_CHUNK], namespace=namespace).vectors
    if current and not (current[_FIRST_CHUNK].metadata or {}).get("quickbasket_help"):
        raise RuntimeError("Help ID already occupied by unrelated data.")
    version = uuid4().hex

    def write(batch: list[Document], ids: list[str]) -> None:
        vectors = embeddings.embed_documents([doc.page_content for doc in batch])
        if len(vectors) != len(batch) or any(len(v) != 768 for v in vectors):
            raise RuntimeError("Incomplete or incompatible help embeddings.")
        rows = [
            {"id": key, "values": vector, "metadata": {
                **doc.metadata, "text": doc.page_content,
                "quickbasket_help": True, "help_version": version,
            }}
            for key, doc, vector in zip(ids, batch, vectors, strict=True)
        ]
        client.upsert(vectors=rows, namespace=namespace)
        _wait_visible(client, namespace, ids, version)

    for start in range(1, len(chunks), 64):
        batch = chunks[start:start + 64]
        write(batch, [f"qb-{version}-{start+i}" for i in range(len(batch))])
    write(chunks[:1], [_FIRST_CHUNK])
    client.delete(namespace=namespace, filter={
        "quickbasket_help": {"$eq": True}, "help_version": {"$ne": version},
    })
    return len(chunks)


def search_help(
    query: str, client: Index | DocumentIndex, embeddings: Embeddings, namespace: str,
    min_score: float | None = None,
) -> list[Document]:
    """Restrict each query to a single published help version."""
    if not query.strip():
        return []
    first = client.fetch(ids=[_FIRST_CHUNK], namespace=namespace).vectors
    if not first or not (first[_FIRST_CHUNK].metadata or {}).get("quickbasket_help"):
        return []
    version = (first[_FIRST_CHUNK].metadata or {}).get("help_version")
    if min_score is None:
        from copilot.config import get_min_score

        min_score = get_min_score()
    vector = embeddings.embed_query(query)
    if len(vector) != 768:
        raise ValueError("Expected a 768-dimensional query.")
    result = client.query(
        vector=vector, namespace=namespace, top_k=3, include_metadata=True,
        filter={"quickbasket_help": {"$eq": True},
                "help_version": {"$eq": version} if version else {"$exists": False}},
    )
    matches = []
    for hit in result["matches"]:
        metadata = dict(hit["metadata"])
        if metadata.get("help_version") == version:
            metadata["score"] = hit["score"]
            doc = Document(page_content=metadata.pop("text"), metadata=metadata)
            matches.append((doc, hit["score"]))
    return select_chunks(matches, min_score)


def select_chunks(
    matches: list[tuple[Document, float]], min_score: float
) -> list[Document]:
    """Keep the three strongest qualifying chunks with their source metadata."""
    eligible = [(doc, score) for doc, score in matches if score >= min_score]
    eligible.sort(key=lambda match: match[1], reverse=True)
    return [doc for doc, _ in eligible[:3]]
