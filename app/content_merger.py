"""
텍스트 추출 결과와 OCR/비전 분석 결과를 병합하는 모듈.

Phase 1: 텍스트형 PDF의 청크 요약 결과를 병합
Phase 2: OCR + 비전 노트를 페이지별로 병합
"""
from __future__ import annotations


def merge_chunk_summaries(summaries: list[str]) -> str:
    """
    청크별 요약 리스트를 하나의 구조화된 노트로 병합한다.

    단순 연결이 아니라 번호를 붙여 구조를 유지한다.
    """
    if not summaries:
        return ""

    if len(summaries) == 1:
        return summaries[0]

    parts = [f"[Part {i + 1}]\n{s}" for i, s in enumerate(summaries)]
    return "\n\n---\n\n".join(parts)


def merge_page_notes(page_notes: list[dict]) -> str:
    """
    OCR + 비전 분석 결과를 페이지 단위로 병합한다.

    Args:
        page_notes: [{"ocr_text": str, "vision_note": str}, ...]
    """
    parts: list[str] = []
    for i, note in enumerate(page_notes):
        ocr = note.get("ocr_text", "").strip()
        vision = note.get("vision_note", "").strip()
        section = f"[Page {i + 1}]"
        if ocr:
            section += f"\nOCR Text:\n{ocr}"
        if vision:
            section += f"\nVision Notes:\n{vision}"
        if ocr or vision:
            parts.append(section)

    return "\n\n".join(parts)
