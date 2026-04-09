"""
LLM 출력 결과를 Jinja2 템플릿으로 렌더링해 .md 파일로 저장한다.
"""
from __future__ import annotations

import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from app.config import OUTPUT_DIR, TEMPLATES_DIR


def build_markdown(post_data: dict) -> str:
    """
    post_data를 템플릿에 렌더링해 Markdown 문자열을 반환한다.

    Args:
        post_data: {"title", "summary", "tags", "body_markdown"}
    """
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = env.get_template("velog_post.md.j2")
    return template.render(**post_data)


def save_markdown(content: str, title: str) -> Path:
    """
    Markdown 문자열을 output/ 디렉토리에 저장하고 경로를 반환한다.

    파일명은 제목에서 특수문자를 제거하고 공백을 '_'로 변환한다.
    """
    safe_title = re.sub(r"[^\w가-힣\s-]", "", title).strip()
    safe_title = re.sub(r"\s+", "_", safe_title)[:80] or "untitled"
    out_path = OUTPUT_DIR / f"{safe_title}.md"

    # 파일명 충돌 시 번호 붙이기
    counter = 1
    while out_path.exists():
        out_path = OUTPUT_DIR / f"{safe_title}_{counter}.md"
        counter += 1

    out_path.write_text(content, encoding="utf-8")
    return out_path
