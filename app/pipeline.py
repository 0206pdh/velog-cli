"""
전체 파이프라인 오케스트레이션.

텍스트 추출 기반으로만 처리한다.
이미지형/혼합형 PDF도 텍스트 레이어에서 추출 가능한 내용만 사용한다.
"""
from __future__ import annotations

from pathlib import Path

from rich.console import Console

from app.classifier import classify_pdf
from app.content_merger import merge_chunk_summaries
from app.markdown_builder import build_markdown, save_markdown
from app.pdf_text_reader import chunk_text, extract_text
from app.summarizer import summarize_chunk, summarize_to_velog_post
from app.velog_publisher import VelogAuthError, VelogAPIError, create_draft

console = Console()


def run_pipeline(pdf_path: str, publish: bool = False) -> Path:
    console.print(f"\n[bold cyan]  PDF loaded:[/bold cyan] {pdf_path}")

    result = classify_pdf(pdf_path)
    console.print(f"[bold cyan]  {result}[/bold cyan]")

    raw_content = _run_text_pipeline(pdf_path)

    if not raw_content.strip():
        raise RuntimeError(
            "텍스트를 추출할 수 없습니다. 이미지 전용 PDF일 수 있습니다."
        )

    console.print("[bold cyan]  Generating Velog post draft...[/bold cyan]")
    post_data = summarize_to_velog_post(raw_content)

    markdown = build_markdown(post_data)
    save_path = save_markdown(markdown, post_data.get("title", "untitled"))
    console.print(f"[bold green]  markdown saved: {save_path}[/bold green]")

    try:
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
    except VelogAuthError as e:
        console.print(f"[yellow]  [VELOG] {e}[/yellow]")
    except VelogAPIError as e:
        console.print(f"[yellow]  [VELOG] 업로드 실패: {e}[/yellow]")

    return save_path


def _run_text_pipeline(pdf_path: str) -> str:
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
