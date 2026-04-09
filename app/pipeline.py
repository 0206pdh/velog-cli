"""
전체 파이프라인 오케스트레이션.

Phase 1: 텍스트형 PDF — 텍스트 추출 → chunking → LLM 요약
Phase 2: 이미지형/혼합형 PDF — 페이지별 Vision 분석 → 병합 → LLM 요약
"""
from __future__ import annotations

from pathlib import Path

from rich.console import Console

from app.classifier import classify_pdf
from app.content_merger import merge_chunk_summaries, merge_page_notes
from app.markdown_builder import build_markdown, save_markdown
from app.pdf_image_renderer import cleanup_render_dir, render_page, render_pages
from app.pdf_text_reader import chunk_text, extract_text, extract_page_text
from app.summarizer import summarize_chunk, summarize_to_velog_post
from app.vision_analyzer import analyze_page_image
from app.velog_publisher import create_draft

console = Console()


def run_pipeline(pdf_path: str, publish: bool = False) -> Path:
    """
    PDF를 처리해 Markdown 초안을 생성하고 Velog에 draft를 올린다.

    Args:
        pdf_path: 처리할 PDF 파일 경로
        publish:  True면 Velog에 즉시 발행, False면 draft (기본값)
    """
    console.print(f"\n[bold cyan]  PDF loaded:[/bold cyan] {pdf_path}")

    # ── Step 1. 문서 유형 판별 ────────────────────────────────────────────
    result = classify_pdf(pdf_path)
    console.print(f"[bold cyan]  {result}[/bold cyan]")

    # ── Step 2. 파이프라인 분기 ──────────────────────────────────────────
    try:
        if result.doc_type == "text":
            raw_content = _run_text_pipeline(pdf_path)

        elif result.doc_type == "image":
            console.print("[cyan]  Image PDF — using Vision API for all pages.[/cyan]")
            raw_content = _run_image_pipeline(pdf_path, result.page_count)

        else:  # hybrid
            console.print(
                f"[cyan]  Hybrid PDF — text pages: {result.text_pages}, "
                f"image pages: {result.image_pages}[/cyan]"
            )
            raw_content = _run_hybrid_pipeline(pdf_path, result)

    finally:
        # 렌더링 임시 파일 정리
        cleanup_render_dir(pdf_path)

    if not raw_content.strip():
        raise RuntimeError("No content could be extracted from the PDF.")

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
        console.print("[yellow]  VELOG_ACCESS_TOKEN not set — skipping Velog upload.[/yellow]")

    return save_path


def _run_text_pipeline(pdf_path: str) -> str:
    """텍스트형 PDF: 추출 → chunking → 중간 요약 → 병합."""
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


def _run_image_pipeline(pdf_path: str, page_count: int) -> str:
    """이미지형 PDF: 전 페이지 렌더링 → Vision 분석 → 병합."""
    console.print(f"[cyan]  Rendering {page_count} pages...[/cyan]")
    image_paths = render_pages(pdf_path)

    page_notes: list[dict] = []
    for i, img_path in enumerate(image_paths, 1):
        console.print(f"[cyan]  Vision analysis: page {i}/{page_count}[/cyan]")
        note = analyze_page_image(img_path)
        if note.strip() and "목차/표지" not in note:
            page_notes.append({"ocr_text": "", "vision_note": note})

    return merge_page_notes(page_notes)


def _run_hybrid_pipeline(pdf_path: str, result) -> str:
    """
    혼합형 PDF: 페이지별 분기.

    텍스트 페이지 → 텍스트 추출
    이미지 페이지 → PNG 렌더링 → Vision 분석
    """
    page_notes: list[dict] = []

    for idx in range(result.page_count):
        page_num = idx + 1
        ptype = result.page_type(idx)

        if ptype == "text":
            text = extract_page_text(pdf_path, idx)
            if text.strip():
                console.print(f"[cyan]  Page {page_num}/{result.page_count} — text[/cyan]")
                page_notes.append({"ocr_text": text, "vision_note": ""})
        else:
            console.print(f"[cyan]  Page {page_num}/{result.page_count} — vision[/cyan]")
            img_path = render_page(pdf_path, idx)
            note = analyze_page_image(img_path)
            if note.strip() and "목차/표지" not in note:
                page_notes.append({"ocr_text": "", "vision_note": note})

    return merge_page_notes(page_notes)
