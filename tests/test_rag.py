from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from types import SimpleNamespace
from random import Random
from pinecone import FetchResponse, Vector

from copilot import config, rag

from copilot.rag import select_chunks


def test_K6_best_three_keep_sources() -> None:
    pages = [
        Document(page_content=str(i), metadata={"file": "fees.md", "title": "Fees", "heading": str(i)})
        for i in range(4)
    ]
    matches = list(zip(pages, [0.6, 0.9, 0.7, 0.8], strict=True))
    assert select_chunks(matches, 0.5) == [pages[1], pages[3], pages[2]]


def test_K7_cutoff_is_inclusive() -> None:
    good = Document(page_content="Delivery")
    weak = Document(page_content="Returns")
    assert select_chunks([(good, 0.7), (weak, 0.69)], 0.7) == [good]


def test_K7_no_evidence() -> None:
    assert select_chunks([], 0.7) == []
    assert select_chunks([(Document(page_content="Unrelated"), 0.1)], 0.7) == []


def test_K3_embedding_configuration() -> None:
    with (
        patch.object(config, "load_dotenv"),
        patch.dict(config.os.environ, {"GOOGLE_API_KEY": "dummy"}, clear=True),
        patch("langchain_google_genai.GoogleGenerativeAIEmbeddings") as factory,
    ):
        assert config.get_embeddings() is factory.return_value
        factory.assert_called_once_with(
            model="gemini-embedding-001", output_dimensionality=768, google_api_key="dummy"
        )


def test_K3_missing_key() -> None:
    with (
        patch.object(config, "load_dotenv"),
        patch.dict(config.os.environ, {}, clear=True),
        pytest.raises(ValueError, match="GOOGLE_API_KEY"),
    ):
        config.get_embeddings()


def test_K2_markdown_sources(tmp_path: Path) -> None:
    (tmp_path / "fees.md").write_text("# Fees\n## Local\nFree\n## Other\nPaid")
    (tmp_path / "secret.json").write_text("ignore")
    chunks = rag.load_chunks(tmp_path, overlap=40)
    assert [c.page_content for c in chunks] == ["Free", "Paid"]
    assert [c.metadata for c in chunks] == [
        {"file": "fees.md", "title": "Fees", "heading": h} for h in ("Local", "Other")
    ]


def test_K2_long_section(tmp_path: Path) -> None:
    body = "".join(f"{i:04d}" for i in range(420))
    (tmp_path / "a.md").write_text("# Page\n## Topic\n### Detail\n" + body)
    chunks = rag.load_chunks(tmp_path, overlap=40)
    assert len(chunks) > 1
    assert all(0 < len(c.page_content) <= 800 for c in chunks)
    assert all(c.metadata["heading"] == "Detail" for c in chunks)
    assert chunks[0].page_content[-40:] == chunks[1].page_content[:40]


def test_K2_no_pages(tmp_path: Path) -> None:
    for folder in (tmp_path, tmp_path / "missing"):
        with pytest.raises(ValueError):
            rag.load_chunks(folder, overlap=40)


class FakeEmbedding(Embeddings):
    def __init__(self, size: int) -> None:
        self.size = size

    def embed_query(self, text: str) -> list[float]:
        return Random(text).choices([-1.0, 1.0], k=self.size)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(text) for text in texts]


class FakeIndex:
    def __init__(self, records: dict | None = None) -> None:
        self.records = records if records is not None else {}

    def close(self) -> None:
        pass

    def upsert(self, vectors: list, namespace: str) -> None:
        assert namespace == "help"
        for row in vectors:
            self.records[row["id"]] = row

    def fetch(self, ids: list, namespace: str) -> FetchResponse:
        assert namespace == "help"
        rows = {i: Vector(**self.records[i]) for i in ids if i in self.records}
        return FetchResponse(namespace=namespace, vectors=rows, usage={})

    def delete(self, filter: dict, namespace: str) -> None:
        assert namespace == "help"
        for key, row in list(self.records.items()):
            if self.matches(row, filter):
                del self.records[key]

    @staticmethod
    def matches(row: dict, criteria: dict) -> bool:
        for key, condition in criteria.items():
            value = row["metadata"].get(key)
            if "$exists" in condition and (key in row["metadata"]) != condition["$exists"]:
                return False
            if "$eq" in condition and value != condition["$eq"]:
                return False
            if "$ne" in condition and value == condition["$ne"]:
                return False
        return True

    def query(self, vector: list, top_k: int, namespace: str, filter: dict,
              include_metadata: bool) -> dict:
        assert namespace == "help" and include_metadata
        hits = [dict(row, score=sum(a*b for a,b in zip(vector, row["values"])) / len(vector))
                for row in self.records.values() if self.matches(row, filter)]
        return {"matches": sorted(hits, key=lambda h: -h["score"])[:top_k]}

    def describe_index_stats(self) -> dict:
        return {"dimension": 768}


@pytest.fixture
def embeddings() -> Embeddings:
    return FakeEmbedding(size=768)


@pytest.mark.parametrize("dimension,metric", [(768, "cosine"), (512, "cosine"), (768, "dotproduct")])
@pytest.mark.parametrize("index_key", ["PINECONE_INDEX", "PINECONE_INDEX_NAME"])
def test_K4_cloud_selection(dimension: int, metric: str, index_key: str) -> None:
    env = {index_key: "help", "PINECONE_API_KEY": "dummy"}
    with patch.dict(config.os.environ, env, clear=True), patch.object(config, "load_dotenv"), patch("pinecone.Pinecone") as factory:
        pc = factory.return_value
        pc.describe_index.return_value = SimpleNamespace(
            dimension=dimension, metric=metric, host="test.invalid", status=SimpleNamespace(ready=True), schema=None
        )
        if dimension == 768 and metric == "cosine":
            assert config.get_pinecone() is pc.Index.return_value
            pc.describe_index.assert_called_once_with("help")
        else:
            with pytest.raises(ValueError):
                config.get_pinecone()
            pc.Index.assert_not_called()


@pytest.mark.parametrize("overlap", [40, 75])
def test_K2_paragraph_overlap_and_content(tmp_path: Path, overlap: int) -> None:
    from langchain_text_splitters import MarkdownHeaderTextSplitter

    paragraphs = [
        " ".join(f"Delivery to zone {i} costs the rate shown at checkout." for i in range(12)),
        " ".join(f"For address {i}, confirm the delivery window before paying." for i in range(12)),
        " ".join(f"Use tracking link {i} to see the latest arrival time." for i in range(12)),
    ]
    page = "# Delivery\n## Charges\n" + "\n\n".join(paragraphs)
    (tmp_path / "fees.md").write_text(page, encoding="utf-8")
    chunks = rag.load_chunks(tmp_path, overlap)
    assert len(chunks) >= 3
    for chunk in chunks:
        assert chunk.metadata == {"file": "fees.md", "title": "Delivery", "heading": "Charges"}
        assert 0 < len(chunk.page_content) <= 800
    for left, right in zip(chunks, chunks[1:]):
        assert left.page_content[-overlap:] == right.page_content[:overlap]
    rebuilt = chunks[0].page_content + "".join(c.page_content[overlap:] for c in chunks[1:])
    # Compare with the full section after the existing Markdown normalization.
    parser = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "1"), ("##", "2")])
    assert rebuilt == parser.split_text(page)[0].page_content
    assert rebuilt.split() == " ".join(paragraphs).split()


@pytest.mark.parametrize("existing", [True, False])
def test_K5_interrupted_rebuild_and_retry(
    tmp_path: Path, embeddings: Embeddings, existing: bool
) -> None:
    page = tmp_path / "help.md"
    storage: dict = {}

    def write_page(version: str, count: int) -> None:
        page.write_text("# Help\n" + "".join(
            f"## Zone {i}\n{version} delivery rate {i}\n" for i in range(count)
        ), encoding="utf-8")

    def search(version: str, i: int) -> list[str]:
        docs = rag.search_help(f"{version} delivery rate {i}", client, embeddings, "help", 0.95)
        return [doc.page_content for doc in docs]

    with closing(FakeIndex(storage)) as client:
        if existing:
            write_page("Old", 70)
            rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        write_page("Next", 70)
        upsert = client.upsert
        batches = 0

        def interrupt(**kwargs: object) -> object:
            nonlocal batches
            batches += 1
            if batches == 2:
                raise RuntimeError("second batch interrupted")
            return upsert(**kwargs)

        with patch.object(client, "upsert", side_effect=interrupt):
            with pytest.raises(RuntimeError, match="second batch"):
                rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert batches == 2

    # Reconnect to the same fake index so recovery cannot depend on process-local state.
    with closing(FakeIndex(storage)) as client:
        for i in (0, 15, 69):
            assert not search("Next", i)
            assert search("Old", i) == ([f"Old delivery rate {i}"] if existing else [])
        write_page("Final", 3)
        for _ in range(2):
            assert rag.rebuild_index(client, embeddings, "help", tmp_path, 40) == 3
            assert len(client.records) == 3
            for i in range(3):
                assert search("Final", i) == [f"Final delivery rate {i}"]
            assert not search("Old", 69)
            assert not search("Next", 15)


def test_K5_incomplete_batch_cannot_publish(tmp_path: Path, embeddings: Embeddings) -> None:
    page = tmp_path / "help.md"
    page.write_text("# Help\nOriginal policy")
    with closing(FakeIndex()) as client:
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        page.write_text("# Help\n## A\nNew A\n## B\nNew B\n## C\nNew C")
        embed = embeddings.embed_documents

        def incomplete(texts: list[str]) -> list[list[float]]:
            return embed(texts[:1])

        with patch.object(type(embeddings), "embed_documents", side_effect=incomplete):
            with pytest.raises(RuntimeError, match="Incomplete"):
                rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert rag.search_help("Original policy", client, embeddings, "help", 0.95)
        assert not rag.search_help("New A", client, embeddings, "help", 0.95)


def test_K5_interrupted_cleanup_and_retry(tmp_path: Path, embeddings: Embeddings) -> None:
    page = tmp_path / "help.md"
    page.write_text("# Help\n## A\nOriginal\n## B\nObsolete")
    with closing(FakeIndex()) as client:
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        page.write_text("# Help\nReplacement")
        with patch.object(client, "delete", side_effect=RuntimeError("cleanup failed")):
            with pytest.raises(RuntimeError, match="cleanup failed"):
                rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert len(client.records) == 2
        assert rag.search_help("Replacement", client, embeddings, "help", 0.95)
        assert not rag.search_help("Obsolete", client, embeddings, "help", 0.95)
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert len(client.records) == 1


def test_K5_legacy_index_survives_embedding_failure(tmp_path: Path, embeddings: Embeddings) -> None:
    with closing(FakeIndex()) as client:
        client.upsert([{"id": rag._FIRST_CHUNK, "values": embeddings.embed_query("Legacy policy"),
                        "metadata": {"quickbasket_help": True, "text": "Legacy policy"}}], "help")
        page = tmp_path / "help.md"
        page.write_text("# Help\n" + "".join(f"## Zone {i}\nRate {i}\n" for i in range(70)))
        embed = embeddings.embed_documents

        def interrupted(texts: list[str]) -> list[list[float]]:
            if "Rate 65" in texts:
                raise RuntimeError("embedding interrupted")
            return embed(texts)

        with patch.object(type(embeddings), "embed_documents", side_effect=interrupted):
            with pytest.raises(RuntimeError, match="embedding interrupted"):
                rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert len(client.records) == 65
        assert rag.search_help("Legacy policy", client, embeddings, "help", 0.95)
        assert not rag.search_help("Rate 1", client, embeddings, "help", 0.95)
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert len(client.records) == 70
        assert not rag.search_help("Legacy policy", client, embeddings, "help", 0.95)
        assert rag.search_help("Rate 65", client, embeddings, "help", 0.95)


def test_K4_requires_explicit_index() -> None:
    with patch.object(config, "load_dotenv"), patch.dict(config.os.environ, {"PINECONE_API_KEY": "dummy"}, clear=True):
        with pytest.raises(ValueError, match="PINECONE_INDEX"):
            config.get_pinecone()


def test_K5_rebuild_and_search(tmp_path: Path, embeddings: Embeddings) -> None:
    page = tmp_path / "fees.md"
    page.write_text("# Fees\n## Local\nDelivery fees\n## Other\nReturns")
    with closing(FakeIndex()) as client:
        for _ in range(2):
            assert rag.rebuild_index(client, embeddings, "help", tmp_path, 40) == 2
            assert len(client.records) == 2
        page.unlink()
        with pytest.raises(ValueError):
            rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert len(client.records) == 2


def test_K6_K7_retrieval(tmp_path: Path, embeddings: Embeddings) -> None:
    with closing(FakeIndex()) as client:
        assert not rag.search_help("Fees", client, embeddings, "help", 0.95)
        (tmp_path / "fees.md").write_text("# Fees\n## Local\nDelivery fees\n## Other\nReturns")
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        results = rag.search_help("Delivery fees", client, embeddings, "help", 0.95)
        assert [doc.page_content for doc in results] == ["Delivery fees"]
        assert results[0].metadata["title"] == "Fees"
        assert results[0].metadata["heading"] == "Local"
        assert results[0].metadata["file"] == "fees.md"
        assert not rag.search_help("Astronomy", client, embeddings, "help", 0.95)


def test_K5_removed_pages_and_unrelated_points(tmp_path: Path, embeddings: Embeddings) -> None:
    page = tmp_path / "policy.md"
    page.write_text("# Policy\n## A\nFees\n## B\nMilk")
    with closing(FakeIndex()) as client:
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        client.upsert([{"id": "private", "metadata": {}, "values": embeddings.embed_query("Private")}], "help")
        page.write_text("# Policy\n## A\nFees")
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
        assert len(client.records) == 2
        for query in ("Milk", "Private"):
            assert not rag.search_help(query, client, embeddings, "help", 0.95)


def test_K7_configured_cutoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MIN_SCORE", "0.65")
    assert config.get_min_score() == 0.65
    for invalid in ("", "nan", "oops"):
        monkeypatch.setenv("MIN_SCORE", invalid)
        with pytest.raises(ValueError, match="MIN_SCORE"):
            config.get_min_score()


def test_K3_K4_config_check(embeddings: Embeddings, capsys: pytest.CaptureFixture[str]) -> None:
    with (
        patch.object(config, "get_embeddings", return_value=embeddings),
        patch.object(config, "get_pinecone", return_value=FakeIndex()),
    ):
        config.check_rag()
    assert "768" in capsys.readouterr().out


def test_K5_rebuild_cli(
    tmp_path: Path, embeddings: Embeddings, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from copilot import cli

    (tmp_path / "page.md").write_text("# Fees\nDelivery")
    monkeypatch.setenv("HELP_DIR", str(tmp_path))
    monkeypatch.setenv("CHUNK_OVERLAP", "40")
    monkeypatch.setenv("PINECONE_NAMESPACE", "help")
    monkeypatch.setattr("sys.argv", ["copilot.cli", "rebuild-index"])
    with (
        patch.object(config, "load_dotenv"),
        patch.object(config, "get_embeddings", return_value=embeddings),
        patch.object(config, "get_pinecone", return_value=FakeIndex()),
    ):
        cli.main()
    assert "1 chunk" in capsys.readouterr().out


def test_K5_missing_index_settings() -> None:
    with patch.object(config, "load_dotenv"), patch.dict(config.os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="HELP_DIR"):
            config.index_settings()


def test_K3_reject_wrong_dimensions() -> None:
    with (
        patch.object(config, "get_embeddings", return_value=FakeEmbedding(size=8)),
        pytest.raises(ValueError, match="768"),
    ):
        config.check_rag()


def test_K4_cloud_requires_credentials() -> None:
    with (
        patch.object(config, "load_dotenv"),
        patch.dict(config.os.environ, {"PINECONE_INDEX": "https://example.invalid"}, clear=True),
        pytest.raises(ValueError, match="PINECONE_API_KEY"),
    ):
        config.get_pinecone()


def test_K5_delayed_visibility_and_timeout() -> None:
    client = FakeIndex()
    client.upsert([{"id": "a", "values": [1.0], "metadata": {"help_version": "v"}}], "help")
    missing = FetchResponse(namespace="help", vectors={}, usage={})
    visible = client.fetch(["a"], "help")
    with patch.object(client, "fetch", side_effect=[missing, visible]), patch.object(rag, "sleep") as pause:
        rag._wait_visible(client, "help", ["a"], "v")
        pause.assert_called_once()
    with patch.object(rag, "monotonic", side_effect=[0, 61]), pytest.raises(RuntimeError, match="Incomplete"):
        rag._wait_visible(client, "help", ["a"], "new")


def test_K5_preserve_unrelated_first_id(tmp_path: Path, embeddings: Embeddings) -> None:
    (tmp_path / "page.md").write_text("# Fees\nDelivery")
    client = FakeIndex()
    client.upsert([{"id": rag._FIRST_CHUNK, "values": [1.0], "metadata": {}}], "help")
    with pytest.raises(RuntimeError, match="unrelated"):
        rag.rebuild_index(client, embeddings, "help", tmp_path, 40)
    assert client.records[rag._FIRST_CHUNK]["metadata"] == {}

def test_K4_document_schema_adapter() -> None:
    from unittest.mock import MagicMock
    from pinecone import Document as Record

    index = MagicMock()
    client = rag.DocumentIndex(index)
    row = {"id": "a", "values": [0.5], "metadata": {"text": "test", "file": "test.md"}}
    client.upsert([row], "help")
    index.documents.upsert.assert_called_once_with(
        namespace="help", documents=[{"_id": "a", "embedding": [0.5], **row["metadata"]}]
    )
    record = Record({"_id": "a", "_score": 0.8, **row["metadata"]})
    index.documents.fetch.return_value.documents = {"a": record}
    assert client.fetch(["a"], "help").vectors["a"].metadata == row["metadata"]
    index.documents.search.return_value.matches = [record]
    result = client.query([0.5], 3, "help", {"quickbasket_help": {"$eq": True}}, True)
    assert result["matches"] == [{"metadata": row["metadata"], "score": 0.8}]
    assert index.documents.search.call_args.kwargs["filter"] == {"quickbasket_help": {"$eq": True}}
    client.delete({"help_version": {"$ne": "new"}}, "help")
    index.documents.delete.assert_called_once_with(namespace="help", filter={"help_version": {"$ne": "new"}})
