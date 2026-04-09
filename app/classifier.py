"""
PDF 문서 유형 판별 모듈.

페이지별 텍스트 추출량을 측정해 텍스트형 / 이미지형 / 혼합형을 판별한다.

반환값:
  "text"   - 텍스트형 PDF (평균 글자 수 ≥ TEXT_PAGE_THRESHOLD)
  "image"  - 이미지형 PDF (평균 글자 수 ≤ IMAGE_PAGE_THRESHOLD)
  "hybrid" - 혼합형 PDF
"""
from __future__ import annotations

from dataclasses import dataclass, field

import fitz  # PyMuPDF

from app.config import IMAGE_PAGE_THRESHOLD, TEXT_PAGE_THRESHOLD


@dataclass
class ClassifyResult:
    doc_type: str                       # "text" | "image" | "hybrid"
    page_count: int
    avg_text_len: float
    text_pages: int
    image_pages: int
    page_char_counts: list[int] = field(default_factory=list)  # 페이지별 글자 수

    def page_type(self, page_idx: int) -> str:
        """0-based 페이지 인덱스로 해당 페이지 타입을 반환한다."""
        if page_idx >= len(self.page_char_counts):
            return "text"
        count = self.page_char_counts[page_idx]
        if count >= TEXT_PAGE_THRESHOLD:
            return "text"
        elif count <= IMAGE_PAGE_THRESHOLD:
            return "image"
        return "text"  # 중간값은 텍스트로 처리

    def __str__(self) -> str:
        return (
            f"document_type={self.doc_type} | "
            f"pages={self.page_count} | "
            f"avg_chars={self.avg_text_len:.0f} | "
            f"text_pages={self.text_pages} | "
            f"image_pages={self.image_pages}"
        )


def classify_pdf(pdf_path: str) -> ClassifyResult:
    """
    PDF 파일을 열어 각 페이지의 텍스트 길이를 측정하고 문서 유형을 판별한다.
    """
    doc = fitz.open(pdf_path)
    page_count = len(doc)

    text_pages = 0
    image_pages = 0
    total_chars = 0
    page_char_counts: list[int] = []

    for page in doc:
        text = page.get_text("text")
        char_count = len(text.strip())
        total_chars += char_count
        page_char_counts.append(char_count)

        if char_count >= TEXT_PAGE_THRESHOLD:
            text_pages += 1
        elif char_count <= IMAGE_PAGE_THRESHOLD:
            image_pages += 1

    doc.close()

    avg = total_chars / page_count if page_count else 0

    if avg >= TEXT_PAGE_THRESHOLD:
        doc_type = "text"
    elif avg <= IMAGE_PAGE_THRESHOLD:
        doc_type = "image"
    else:
        doc_type = "hybrid"

    return ClassifyResult(
        doc_type=doc_type,
        page_count=page_count,
        avg_text_len=avg,
        text_pages=text_pages,
        image_pages=image_pages,
        page_char_counts=page_char_counts,
    )
