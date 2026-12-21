from langchain_core.documents import Document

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
    from unittest.mock import patch

    from copilot import config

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
    from unittest.mock import patch

    import pytest

    from copilot import config

    with (
        patch.object(config, "load_dotenv"),
        patch.dict(config.os.environ, {}, clear=True),
        pytest.raises(ValueError, match="GOOGLE_API_KEY"),
    ):
        config.get_embeddings()
