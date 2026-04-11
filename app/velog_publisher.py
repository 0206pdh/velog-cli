"""
Velog GraphQL API로 draft 생성 또는 발행을 처리한다.

Velog는 공식 REST API가 없어서 GraphQL 엔드포인트를 직접 사용한다.
access token은 velog.io 쿠키의 `access_token` 값이다.
"""
from __future__ import annotations

from pathlib import Path

import requests

from app.config import VELOG_ACCESS_TOKEN, VELOG_USERNAME

VELOG_GRAPHQL_URL = "https://v3.velog.io/graphql"

_WRITE_POST_MUTATION = """
mutation WritePost($input: WritePostInput!) {
  writePost(input: $input) {
    id
    title
    url_slug
    is_private
    is_temp
  }
}
"""


def create_draft(
    md_path: Path,
    title: str,
    tags: list[str],
    publish: bool = False,
) -> dict | None:
    """
    Velog에 draft(임시 저장) 또는 발행 포스트를 생성한다.

    Args:
        md_path:  저장된 Markdown 파일 경로
        title:    포스트 제목
        tags:     태그 리스트
        publish:  True면 즉시 발행, False면 draft(기본값)

    Returns:
        Velog API 응답 데이터 or None (토큰 미설정/만료 시)

    Raises:
        VelogAuthError: 토큰 만료 또는 인증 실패
        VelogAPIError: 그 외 API 오류
    """
    if not VELOG_ACCESS_TOKEN:
        return None

    body = md_path.read_text(encoding="utf-8")

    variables = {
        "input": {
            "title": title,
            "body": body,
            "tags": tags,
            "is_markdown": True,
            "is_temp": not publish,
            "is_private": False,
            "url_slug": _make_slug(title),
            "thumbnail": None,
            "meta": {},
            "series_id": None,
        }
    }

    headers = {
        "Content-Type": "application/json",
        "Cookie": f"access_token={VELOG_ACCESS_TOKEN}",
    }

    resp = requests.post(
        VELOG_GRAPHQL_URL,
        json={"query": _WRITE_POST_MUTATION, "variables": variables},
        headers=headers,
        timeout=30,
    )

    if resp.status_code == 401:
        raise VelogAuthError(
            "Velog access token이 만료됐습니다.\n"
            "  velog.io 로그인 → 개발자도구 → Application → Cookies → access_token 값 복사\n"
            f"  ~/.velog/.env 의 VELOG_ACCESS_TOKEN 값을 교체하세요."
        )

    resp.raise_for_status()
    data = resp.json()

    errors = data.get("errors")
    if errors:
        raise VelogAPIError(f"Velog API error: {errors}")

    return data["data"]["writePost"]


class VelogAuthError(Exception):
    pass


class VelogAPIError(Exception):
    pass


def _make_slug(title: str) -> str:
    """제목을 URL slug 형태로 변환한다."""
    import re
    slug = re.sub(r"[^\w가-힣\s-]", "", title).strip()
    slug = re.sub(r"\s+", "-", slug).lower()
    return slug[:100] or "untitled"
