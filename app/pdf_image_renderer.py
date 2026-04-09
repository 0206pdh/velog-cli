"""
PDF 페이지를 PNG로 렌더링하는 모듈.
"""
from __future__ import annotations

import shutil
from pathlib import Path

import fitz


def render_pages(pdf_path: str, dpi: int = 150) -> list[Path]:
    """
    PDF 전체 페이지를 PNG로 렌더링해 경로 리스트를 반환한다.

    Args:
        pdf_path: PDF 파일 경로
        dpi: 렌더링 해상도 (높을수록 Vision 정확도 향상, 기본 150)
    """
    doc = fitz.open(pdf_path)
    out_dir = _make_render_dir(pdf_path)
    mat = fitz.Matrix(dpi / 72, dpi / 72)

    paths: list[Path] = []
    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=mat)
        out_path = out_dir / f"page_{i + 1:04d}.png"
        pix.save(str(out_path))
        paths.append(out_path)

    doc.close()
    return paths


def render_page(pdf_path: str, page_idx: int, dpi: int = 150) -> Path:
    """
    PDF의 특정 페이지(0-based) 하나만 PNG로 렌더링해 경로를 반환한다.

    Hybrid 파이프라인에서 이미지 페이지만 선택적으로 렌더링할 때 사용한다.
    """
    doc = fitz.open(pdf_path)
    out_dir = _make_render_dir(pdf_path)
    mat = fitz.Matrix(dpi / 72, dpi / 72)

    page = doc[page_idx]
    pix = page.get_pixmap(matrix=mat)
    out_path = out_dir / f"page_{page_idx + 1:04d}.png"
    pix.save(str(out_path))

    doc.close()
    return out_path


def cleanup_render_dir(pdf_path: str) -> None:
    """렌더링 임시 디렉토리를 삭제한다."""
    render_dir = _make_render_dir(pdf_path)
    if render_dir.exists():
        shutil.rmtree(render_dir)


def _make_render_dir(pdf_path: str) -> Path:
    base = Path(pdf_path).stem
    out_dir = Path(pdf_path).parent / f"_render_{base}"
    out_dir.mkdir(exist_ok=True)
    return out_dir
