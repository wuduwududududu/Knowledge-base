from app.services.classifier import classify_document, classify_question
from app.services.documents import chunk_text, clean_text
from app.services.llm import LocalHashEmbeddingClient


def test_clean_text_removes_empty_lines() -> None:
    raw = "第一行\n\n  \n第二行  "
    assert clean_text(raw) == "第一行\n第二行"


def test_chunk_text_generates_multiple_chunks() -> None:
    text = "a" * 1000
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert len(chunks) >= 3
    assert all(chunks)


def test_classification_returns_expected_category() -> None:
    assert classify_question("请假审批流程是什么？") == "制度类"
    assert classify_document("产品参数和定价说明", "产品说明.txt") == "产品类"


def test_local_embedding_client_returns_fixed_dimension() -> None:
    client = LocalHashEmbeddingClient(dimension=64)
    vectors = client.embed(["请假审批流程", "产品定价说明"])
    assert len(vectors) == 2
    assert len(vectors[0]) == 64
    assert vectors[0] != vectors[1]


def test_local_embedding_client_handles_similar_chinese_sentences() -> None:
    client = LocalHashEmbeddingClient(dimension=128)
    question, answer = client.embed(
        [
            "请假审批流程是什么？",
            "请假审批流程：1天内由直属主管审批，超过1天由部门经理审批。",
        ]
    )
    similarity = sum(left * right for left, right in zip(question, answer))
    assert similarity > 0
