"""
pdf-to-velog CLI 진입점.

사용법:
  python -m app.main input/sample.pdf
  python -m app.main input/sample.pdf --publish
"""
from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from app.pipeline import run_pipeline

app = typer.Typer(
    name="pdf-to-velog",
    help=(
        "PDF to Velog Auto Draft Pipeline.\n\n"
        "Converts a PDF study material into a Velog blog draft."
    ),
    add_completion=False,
    no_args_is_help=True,
)

console = Console()


@app.command()
def main(
    pdf_path: Path = typer.Argument(
        ...,
        help="Path to the PDF file to process",
        exists=True,
        readable=True,
    ),
    publish: bool = typer.Option(
        False,
        "--publish",
        help="Publish immediately to Velog (default: create draft only)",
    ),
) -> None:
    """
    Process a PDF and create a Velog draft post.

    By default, creates a draft (is_temp=True) for manual review.
    Use --publish to publish immediately.

    \b
    Examples:
        velog input/aws-study.pdf
        velog input/aws-study.pdf --publish
        velog /path/to/any/file.pdf
    """
    try:
        save_path = run_pipeline(str(pdf_path), publish=publish)
        console.print(f"\n[bold green]Done![/bold green] Output: {save_path}\n")
    except RuntimeError as e:
        console.print(f"[bold red][ERROR][/bold red] {e}")
        raise typer.Exit(code=1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")
        raise typer.Exit(code=0)


if __name__ == "__main__":
    app()
