"""
텍스트형 PDF에서 텍스트를 추출하고 정규화한다.

처리 흐름:
  페이지 텍스트 추출 → normalize → chunking
"""
from __future__ import annotations

import re

import fitz

from app.config import CHUNK_SIZE


def extract_text(pdf_path: str) -> str:
    """PDF에서 전체 텍스트를 추출해 정규화된 문자열로 반환한다."""
    doc = fitz.open(pdf_path)
    pages: list[str] = []

    for page in doc:
        text = page.get_text("text")
        pages.append(_normalize(text))

    doc.close()
    return "\n\n".join(p for p in pages if p.strip())


def extract_page_text(pdf_path: str, page_idx: int) -> str:
    """특정 페이지(0-based) 하나의 텍스트만 추출해 반환한다."""
    doc = fitz.open(pdf_path)
    text = doc[page_idx].get_text("text")
    doc.close()
    return _normalize(text)


def chunk_text(text: str) -> list[str]:
    """긴 텍스트를 CHUNK_SIZE 기준으로 청크 리스트로 분할한다."""
    if len(text) <= CHUNK_SIZE:
        return [text]

    chunks: list[str] = []
    paragraphs = text.split("\n\n")
    current = ""

    for para in paragraphs:
        if len(current) + len(para) > CHUNK_SIZE and current:
            chunks.append(current.strip())
            current = para
        else:
            current += "\n\n" + para if current else para

    if current.strip():
        chunks.append(current.strip())

    return chunks


def _normalize(text: str) -> str:
    """페이지 텍스트 노이즈를 제거한다."""
    # 하이픈 줄바꿈 복원 (예: "algo-\nrithm" → "algorithm")
    text = re.sub(r"-\n(\w)", lambda m: m.group(1), text)
    # 페이지 번호 라인 제거 (단독 숫자 줄)
    text = re.sub(r"^\s*\d+\s*$", "", text, flags=re.MULTILINE)
    # 연속 공백 정리
    text = re.sub(r" {2,}", " ", text)
    # 연속 빈 줄 정리
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
