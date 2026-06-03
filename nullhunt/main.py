from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from .profiler import profile_dataset
from .scorer import compute_score
from .display import (
    console,
    render_header,
    render_score,
    render_column_table,
    render_issues_summary,
)

app = typer.Typer(
    name="nullhunt",
    help="[bold cyan]nullhunt[/] — fast data quality profiler for CSV datasets.",
    rich_markup_mode="rich",
    no_args_is_help=True,
)


@app.command()
def profile(
    path: Path = typer.Argument(..., help="Path to the CSV file to profile."),
    separator: str = typer.Option(",", "--sep", "-s", help="CSV column separator."),
    samples: bool = typer.Option(False, "--samples", help="Show sample values per column."),
    issues_only: bool = typer.Option(False, "--issues", "-i", help="Only show columns with problems."),
):
    """
    Profile a CSV dataset: nulls, duplicates, outliers, type mismatches, and a quality score.
    """
    if not path.exists():
        console.print(f"[bold red]Error:[/] File not found: {path}")
        raise typer.Exit(1)

    if path.suffix.lower() not in (".csv", ".tsv", ".txt"):
        console.print("[bold yellow]Warning:[/] File extension is not .csv — attempting to parse anyway.")

    with console.status("[cyan]Loading and profiling dataset…[/]"):
        try:
            dataset = profile_dataset(path, separator=separator)
        except Exception as e:
            console.print(f"[bold red]Failed to parse file:[/] {e}")
            raise typer.Exit(1)

    score = compute_score(dataset)

    render_header(dataset)
    render_score(score)

    cols = dataset.columns
    if issues_only:
        cols = [c for c in cols if c.null_pct > 5 or c.outlier_pct > 5 or c.mismatch_pct > 5]
        if not cols:
            console.print("[bold green]✔ No issues found — all columns look clean.[/]")
            raise typer.Exit(0)

    render_column_table(cols, show_samples=samples)
    render_issues_summary(dataset.columns)


@app.command()
def score(
    path: Path = typer.Argument(..., help="Path to the CSV file."),
    separator: str = typer.Option(",", "--sep", "-s", help="CSV column separator."),
):
    """
    Print only the quality score and grade — no full profile table.
    """
    if not path.exists():
        console.print(f"[bold red]Error:[/] File not found: {path}")
        raise typer.Exit(1)

    with console.status("[cyan]Scoring dataset…[/]"):
        dataset = profile_dataset(path, separator=separator)

    quality = compute_score(dataset)
    render_score(quality)


def main():
    app()
