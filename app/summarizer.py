"""
LLM 요약 및 Velog용 글 초안 생성 모듈.

흐름:
  1. 청크별 중간 요약 생성
  2. 병합된 중간 요약을 기반으로 최종 Velog 포스트 생성
"""
from __future__ import annotations

import json
import re

from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_MODEL
from app.prompts import CHUNK_SUMMARY_PROMPT, VELOG_POST_PROMPT


def summarize_chunk(text: str) -> str:
    """청크 하나를 중간 요약한다."""
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "user",
                "content": CHUNK_SUMMARY_PROMPT.format(text=text),
            }
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content or ""


def summarize_to_velog_post(content: str) -> dict:
    """
    최종 병합된 내용을 받아 Velog 포스트 데이터를 생성한다.

    Returns:
        {"title": str, "summary": str, "tags": list[str], "body_markdown": str}
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "user",
                "content": VELOG_POST_PROMPT.format(content=content),
            }
        ],
        temperature=0.4,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content or "{}"
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        # JSON 파싱 실패 시 본문 전체를 body로 처리
        data = {
            "title": "제목 없음",
            "summary": "",
            "tags": [],
            "body_markdown": raw,
        }

    return data
