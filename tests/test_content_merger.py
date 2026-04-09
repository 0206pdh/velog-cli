"""
content_merger 모듈 단위 테스트.
"""
from __future__ import annotations

from app.content_merger import merge_chunk_summaries, merge_page_notes


def test_merge_single_chunk():
    result = merge_chunk_summaries(["Only one chunk"])
    assert result == "Only one chunk"


def test_merge_empty():
    result = merge_chunk_summaries([])
    assert result == ""


def test_merge_multiple_chunks():
    result = merge_chunk_summaries(["First", "Second", "Third"])
    assert "[Part 1]" in result
    assert "[Part 2]" in result
    assert "[Part 3]" in result
    assert "First" in result
    assert "---" in result


def test_merge_page_notes_with_ocr_and_vision():
    notes = [
        {"ocr_text": "NAT Gateway text", "vision_note": "Diagram of VPC"},
        {"ocr_text": "", "vision_note": "Flowchart explanation"},
    ]
    result = merge_page_notes(notes)
    assert "[Page 1]" in result
    assert "NAT Gateway text" in result
    assert "Diagram of VPC" in result
    assert "[Page 2]" in result
    assert "Flowchart explanation" in result


def test_merge_page_notes_skips_empty():
    notes = [
        {"ocr_text": "", "vision_note": ""},
        {"ocr_text": "Real content", "vision_note": ""},
    ]
    result = merge_page_notes(notes)
    assert "[Page 1]" not in result
    assert "[Page 2]" in result
