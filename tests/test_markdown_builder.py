"""
markdown_builder 모듈 단위 테스트.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from app.markdown_builder import build_markdown, save_markdown


SAMPLE_POST = {
    "title": "Docker Multi-stage Build",
    "summary": "이미지 크기를 줄이는 방법을 정리했다.",
    "tags": ["docker", "devops"],
    "body_markdown": "## 왜 필요한가\n\nDocker 이미지 크기를 줄이기 위해서다.",
}


def test_build_markdown_contains_title():
    md = build_markdown(SAMPLE_POST)
    assert "# Docker Multi-stage Build" in md


def test_build_markdown_contains_summary():
    md = build_markdown(SAMPLE_POST)
    assert "이미지 크기를 줄이는 방법을 정리했다." in md


def test_build_markdown_contains_tags():
    md = build_markdown(SAMPLE_POST)
    assert "#docker" in md
    assert "#devops" in md


def test_save_markdown_creates_file(tmp_path, monkeypatch):
    monkeypatch.setattr("app.markdown_builder.OUTPUT_DIR", tmp_path)

    content = "# Test\n\nContent"
    path = save_markdown(content, "Test Title")

    assert path.exists()
    assert path.read_text(encoding="utf-8") == content


def test_save_markdown_avoids_collision(tmp_path, monkeypatch):
    monkeypatch.setattr("app.markdown_builder.OUTPUT_DIR", tmp_path)

    path1 = save_markdown("content1", "Same Title")
    path2 = save_markdown("content2", "Same Title")

    assert path1 != path2
    assert path1.exists()
    assert path2.exists()
