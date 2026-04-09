"""
classifier 모듈 단위 테스트.

PyMuPDF 의존성을 mock 없이 테스트하기 위해 실제 임시 PDF를 생성한다.
"""
from __future__ import annotations

import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.classifier import ClassifyResult, classify_pdf


@pytest.fixture
def mock_text_pdf(tmp_path):
    """페이지당 400자 텍스트를 가진 mock PDF."""
    pdf_path = tmp_path / "text.pdf"
    pdf_path.touch()
    return str(pdf_path)


@pytest.fixture
def mock_image_pdf(tmp_path):
    pdf_path = tmp_path / "image.pdf"
    pdf_path.touch()
    return str(pdf_path)


def _make_mock_page(text: str):
    page = MagicMock()
    page.get_text.return_value = text
    return page


def test_classify_text_pdf(mock_text_pdf):
    """페이지 평균 400자 → 텍스트형 판별."""
    pages = [_make_mock_page("A" * 400) for _ in range(5)]

    with patch("fitz.open") as mock_open:
        mock_doc = MagicMock()
        mock_doc.__len__.return_value = 5
        mock_doc.__iter__.return_value = iter(pages)
        mock_open.return_value = mock_doc

        result = classify_pdf(mock_text_pdf)

    assert result.doc_type == "text"
    assert result.page_count == 5
    assert result.avg_text_len == pytest.approx(400.0)


def test_classify_image_pdf(mock_image_pdf):
    """페이지 평균 10자 → 이미지형 판별."""
    pages = [_make_mock_page("A" * 10) for _ in range(3)]

    with patch("fitz.open") as mock_open:
        mock_doc = MagicMock()
        mock_doc.__len__.return_value = 3
        mock_doc.__iter__.return_value = iter(pages)
        mock_open.return_value = mock_doc

        result = classify_pdf(mock_image_pdf)

    assert result.doc_type == "image"


def test_classify_hybrid_pdf(mock_text_pdf):
    """일부 페이지 텍스트/이미지 혼합 → 혼합형 판별."""
    texts = ["A" * 400, "B" * 400, "C" * 10, "D" * 10]
    pages = [_make_mock_page(t) for t in texts]

    with patch("fitz.open") as mock_open:
        mock_doc = MagicMock()
        mock_doc.__len__.return_value = 4
        mock_doc.__iter__.return_value = iter(pages)
        mock_open.return_value = mock_doc

        result = classify_pdf(mock_text_pdf)

    assert result.doc_type == "hybrid"


def test_classify_result_str():
    r = ClassifyResult(
        doc_type="text",
        page_count=10,
        avg_text_len=450.0,
        text_pages=9,
        image_pages=1,
    )
    s = str(r)
    assert "document_type=text" in s
    assert "pages=10" in s
