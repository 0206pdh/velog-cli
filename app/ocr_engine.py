"""
OCR 모듈 — GPT-4o Vision 기반으로 구현.

전통적인 Tesseract/PaddleOCR 대신 Vision API를 사용한다.
슬라이드, 표, 다이어그램처럼 구조화된 이미지에서 더 높은 품질을 제공한다.
"""
from __future__ import annotations

from pathlib import Path

from app.vision_analyzer import analyze_page_image


def run_ocr(image_path: Path) -> str:
    """
    이미지 파일을 Vision API로 분석해 구조화된 텍스트를 반환한다.

    GPT-4o Vision이 OCR + 의미 이해를 동시에 수행하므로
    별도의 OCR 엔진 없이 더 높은 품질의 결과를 제공한다.
    """
    return analyze_page_image(image_path)
