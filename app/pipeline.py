"""
전체 파이프라인 오케스트레이션.

Phase 1: 텍스트형 PDF MVP
Phase 2: 이미지형 PDF (OCR + 비전) — 구현 예정
"""
from __future__ import annotations

from pathlib import Path

from rich.console import Console

from app.classifier import classify_pdf
from app.content_merger import merge_chunk_summaries
from app.markdown_builder import build_markdown, save_markdown
from app.pdf_text_reader import chunk_text, extract_text
from app.summarizer import summarize_chunk, summarize_to_velog_post
from app.velog_publisher import create_draft

console = Console()


def run_pipeline(pdf_path: str, publish: bool = False) -> Path:
    """
    PDF를 처리해 Markdown 초안을 생성하고 Velog에 draft를 올린다.

    Args:
        pdf_path: 처리할 PDF 파일 경로
        publish:  True면 Velog에 즉시 발행, False면 draft (기본값)

    Returns:
        저장된 Markdown 파일 경로
    """
    console.print(f"\n[bold cyan]  PDF loaded:[/bold cyan] {pdf_path}")

    # ── Step 1. 문서 유형 판별 ────────────────────────────────────────────
    result = classify_pdf(pdf_path)
    console.print(f"[bold cyan]  {result}[/bold cyan]")

    # ── Step 2. 파이프라인 분기 ──────────────────────────────────────────
    if result.doc_type == "text":
        raw_content = _run_text_pipeline(pdf_path)

    elif result.doc_type == "image":
        console.print(
            "[yellow]  Image PDF detected. "
            "OCR pipeline is not implemented yet (Phase 2).\n"
            "  Falling back to text extraction — results may be incomplete.[/yellow]"
        )
        raw_content = _run_text_pipeline(pdf_path)

    else:  # hybrid
        console.print(
            "[yellow]  Hybrid PDF detected. "
            "Processing with text pipeline for now (page-level split planned for Phase 3).[/yellow]"
        )
        raw_content = _run_text_pipeline(pdf_path)

    if not raw_content.strip():
        raise RuntimeError(
            "No content could be extracted from the PDF. "
            "If this is an image-only PDF, Phase 2 OCR support is required."
        )

    # ── Step 3. LLM 글쓰기 ──────────────────────────────────────────────
    console.print("[bold cyan]  Generating Velog post draft...[/bold cyan]")
    post_data = summarize_to_velog_post(raw_content)

    # ── Step 4. Markdown 저장 ────────────────────────────────────────────
    markdown = build_markdown(post_data)
    save_path = save_markdown(markdown, post_data.get("title", "untitled"))
    console.print(f"[bold green]  markdown saved: {save_path}[/bold green]")

    # ── Step 5. Velog draft 생성 ─────────────────────────────────────────
    draft = create_draft(
        md_path=save_path,
        title=post_data.get("title", "untitled"),
        tags=post_data.get("tags", []),
        publish=publish,
    )

    if draft:
        action = "published" if publish else "draft created"
        console.print(f"[bold green]  velog {action}:[/bold green] {draft.get('url_slug')}")
    else:
        console.print(
            "[yellow]  VELOG_ACCESS_TOKEN not set — skipping Velog upload.[/yellow]"
        )

    return save_path


def _run_text_pipeline(pdf_path: str) -> str:
    """
    텍스트형 PDF 파이프라인.

    텍스트 추출 → chunking → 청크별 중간 요약 → 병합
    """
    console.print("[cyan]  Extracting text...[/cyan]")
    full_text = extract_text(pdf_path)

    chunks = chunk_text(full_text)
    console.print(f"[cyan]  Split into {len(chunks)} chunk(s)[/cyan]")

    if len(chunks) == 1:
        return full_text

    summaries: list[str] = []
    for i, chunk in enumerate(chunks, 1):
        console.print(f"[cyan]  Summarizing chunk {i}/{len(chunks)}...[/cyan]")
        summaries.append(summarize_chunk(chunk))

    return merge_chunk_summaries(summaries)
