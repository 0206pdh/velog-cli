"""
GPT-4o Vision 기반 페이지 분석 모듈.

이미지형 페이지(슬라이드, 캡처, 도식 등)에서 텍스트 추출 대신
Vision API를 사용해 페이지 내용을 구조화된 노트로 변환한다.
"""
from __future__ import annotations

import base64
from pathlib import Path

from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_MODEL

_PROMPT = """\
이 슬라이드/페이지를 분석해서 아래 형식으로 핵심 내용을 정리해줘.

규칙:
- 페이지에 보이는 내용만 정리해라. 없는 내용은 추가하지 마라.
- 표가 있으면 핵심 비교 포인트를 정리해라.
- 다이어그램/흐름도가 있으면 흐름과 의미를 설명해라.
- 제목, 키워드, 강조된 내용을 우선적으로 포함해라.
- 페이지가 목차나 표지면 "목차/표지 페이지" 라고만 써라.

출력 형식:
## [페이지 핵심 주제]
- 핵심 포인트 1
- 핵심 포인트 2
..."""


def analyze_page_image(image_path: Path) -> str:
    """
    페이지 PNG를 GPT-4o Vision으로 분석해 구조화된 노트를 반환한다.

    Returns:
        Markdown 형식의 페이지 노트 (한국어)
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
                    {"type": "text", "text": _PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{b64}",
                            "detail": "high",
                        },
                    },
                ],
            }
        ],
        max_tokens=1000,
    )

    return response.choices[0].message.content or ""
