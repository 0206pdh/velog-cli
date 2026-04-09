"""
classifier 모듈 단위 테스트.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from app.classifier import ClassifyResult, classify_pdf


def _make_mock_page(text: str):
    page = MagicMock()
    page.get_text.return_value = text
    return page


def _mock_doc(pages: list):
    mock_doc = MagicMock()
    mock_doc.__len__.return_value = len(pages)
    mock_doc.__iter__.return_value = iter(pages)
    return mock_doc


def test_classify_text_pdf(tmp_path):
    pages = [_make_mock_page("A" * 400) for _ in range(5)]
    with patch("fitz.open", return_value=_mock_doc(pages)):
        result = classify_pdf(str(tmp_path / "text.pdf"))

    assert result.doc_type == "text"
    assert result.page_count == 5
    assert result.avg_text_len == pytest.approx(400.0)
    assert len(result.page_char_counts) == 5
    assert all(c == 400 for c in result.page_char_counts)


def test_classify_image_pdf(tmp_path):
    pages = [_make_mock_page("A" * 10) for _ in range(3)]
    with patch("fitz.open", return_value=_mock_doc(pages)):
        result = classify_pdf(str(tmp_path / "image.pdf"))

    assert result.doc_type == "image"
    assert len(result.page_char_counts) == 3


def test_classify_hybrid_pdf(tmp_path):
    texts = ["A" * 400, "B" * 400, "C" * 10, "D" * 10]
    pages = [_make_mock_page(t) for t in texts]
    with patch("fitz.open", return_value=_mock_doc(pages)):
        result = classify_pdf(str(tmp_path / "hybrid.pdf"))

    assert result.doc_type == "hybrid"


def test_page_type_text(tmp_path):
    pages = [_make_mock_page("A" * 400), _make_mock_page("B" * 10)]
    with patch("fitz.open", return_value=_mock_doc(pages)):
        result = classify_pdf(str(tmp_path / "test.pdf"))

    assert result.page_type(0) == "text"
    assert result.page_type(1) == "image"


def test_classify_result_str():
    r = ClassifyResult(
        doc_type="text",
        page_count=10,
        avg_text_len=450.0,
        text_pages=9,
        image_pages=1,
        page_char_counts=[450] * 10,
    )
    s = str(r)
    assert "document_type=text" in s
    assert "pages=10" in s
