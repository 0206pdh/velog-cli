"""
pdf_text_reader 모듈 단위 테스트.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from app.pdf_text_reader import _normalize, chunk_text, extract_text


def test_normalize_removes_page_numbers():
    text = "Some content\n\n42\n\nMore content"
    result = _normalize(text)
    assert "42" not in result.split()
    assert "Some content" in result
    assert "More content" in result


def test_normalize_restores_hyphen_linebreak():
    text = "algo-\nrithm is useful"
    result = _normalize(text)
    assert "algorithm" in result


def test_normalize_collapses_blank_lines():
    text = "First\n\n\n\nSecond"
    result = _normalize(text)
    assert "\n\n\n" not in result


def test_chunk_text_short_stays_single():
    text = "Short text"
    chunks = chunk_text(text)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_splits_long_text():
    # 각 단락 1000자, 20개 = 20000자 → CHUNK_SIZE(12000) 기준으로 분할 예상
    paragraphs = [("X" * 1000) for _ in range(20)]
    text = "\n\n".join(paragraphs)
    chunks = chunk_text(text)
    assert len(chunks) >= 2
    for chunk in chunks:
        assert len(chunk) <= 13000  # 약간의 여유


def test_extract_text_joins_pages():
    pages = [MagicMock(), MagicMock()]
    pages[0].get_text.return_value = "Page one content with enough text"
    pages[1].get_text.return_value = "Page two content with enough text"

    with patch("fitz.open") as mock_open:
        mock_doc = MagicMock()
        mock_doc.__iter__.return_value = iter(pages)
        mock_open.return_value = mock_doc

        result = extract_text("dummy.pdf")

    assert "Page one" in result
    assert "Page two" in result
