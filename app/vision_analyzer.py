"""
비전 모델 페이지 분석 모듈. (Phase 2 대응)

이미지형 PDF 페이지에서 OCR만으로 잡히지 않는 표/도식/다이어그램의
의미를 멀티모달 LLM으로 보완한다.
"""
from __future__ import annotations

import base64
from pathlib import Path

from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_MODEL


def analyze_page_image(image_path: Path) -> str:
    """
    페이지 이미지를 GPT-4o Vision에 전달해 내용 설명을 생성한다.

    Returns:
        페이지 내용에 대한 자연어 설명 (한국어)
    """
    client = OpenAI(api_key=OPENAI_API_KEY)

    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "이 슬라이드/페이지의 핵심 내용을 기술 블로그 스터디 노트 형식으로 설명해줘. "
                            "표, 다이어그램, 흐름도가 있으면 그 의미도 포함해줘. "
                            "없는 내용은 추가하지 말고, 원문에 있는 내용만 요약해줘."
                        ),
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64}"},
                    },
                ],
            }
        ],
        max_tokens=1000,
    )

    return response.choices[0].message.content or ""
