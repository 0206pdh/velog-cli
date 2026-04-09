"""
이미지형 PDF의 각 페이지를 PNG로 렌더링한다. (Phase 2 대응)
"""
from __future__ import annotations

from pathlib import Path

import fitz


def render_pages(pdf_path: str, dpi: int = 150) -> list[Path]:
    """
    PDF 각 페이지를 PNG 이미지로 렌더링해 임시 경로 리스트를 반환한다.

    Args:
        pdf_path: PDF 파일 경로
        dpi: 렌더링 해상도 (낮을수록 빠름, 높을수록 OCR 정확도 향상)
    """
    doc = fitz.open(pdf_path)
    base = Path(pdf_path).stem
    out_dir = Path(pdf_path).parent / f"_render_{base}"
    out_dir.mkdir(exist_ok=True)

    paths: list[Path] = []
    mat = fitz.Matrix(dpi / 72, dpi / 72)

    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=mat)
        out_path = out_dir / f"page_{i + 1:04d}.png"
        pix.save(str(out_path))
        paths.append(out_path)

    doc.close()
    return paths
