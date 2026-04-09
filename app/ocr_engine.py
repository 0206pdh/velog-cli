"""
OCR 엔진 모듈. (Phase 2 대응)

현재는 stub 구현. Phase 2에서 Tesseract 또는 PaddleOCR로 교체한다.
"""
from __future__ import annotations

from pathlib import Path


def run_ocr(image_path: Path) -> str:
    """
    이미지 파일에 OCR을 적용해 텍스트를 반환한다.

    Phase 2 구현 전까지는 빈 문자열을 반환한다.
    """
    raise NotImplementedError(
        "OCR engine not implemented yet. Phase 2 will add Tesseract/PaddleOCR support."
    )
