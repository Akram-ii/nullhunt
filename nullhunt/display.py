from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from rich.text import Text
from rich.columns import Columns

from .profiler import DatasetProfile, ColumnProfile
from .scorer import QualityScore

console = Console()


def _pct_color(pct: float, warn: float = 5.0, danger: float = 20.0) -> str:
    if pct >= danger:
        return "red"
    elif pct >= warn:
        return "yellow"
    return "green"


def _score_color(score: float) -> str:
    if score >= 75:
        return "green"
    elif score >= 50:
        return "yellow"
    return "red"


def _grade_color(grade: str) -> str:
    return {"A": "bright_green", "B": "green", "C": "yellow", "D": "red", "F": "bright_red"}.get(grade, "white")


def render_header(profile: DatasetProfile) -> None:
    rows, cols = profile.shape
    console.print(
        Panel(
            f"[bold cyan]File:[/] {profile.path}\n"
            f"[bold cyan]Rows:[/] {rows:,}    [bold cyan]Columns:[/] {cols}    "
            f"[bold cyan]Total cells:[/] {profile.total_cells:,}",
            title="[bold white]nullhunt[/] — Data Quality Profiler",
            border_style="cyan",
        )
    )


def render_score(score: QualityScore) -> None:
    grade_col = _grade_color(score.grade)

    score_table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    score_table.add_column(justify="right", style="dim")
    score_table.add_column()

    score_table.add_row("Nulls",        f"[{_score_color(score.null_score)}]{score.null_score}[/]")
    score_table.add_row("Duplicates",   f"[{_score_color(score.duplicate_score)}]{score.duplicate_score}[/]")
    score_table.add_row("Outliers",     f"[{_score_color(score.outlier_score)}]{score.outlier_score}[/]")
    score_table.add_row("Type issues",  f"[{_score_color(score.mismatch_score)}]{score.mismatch_score}[/]")

    overall_text = Text(f"  {score.overall} / 100  ", style=f"bold {_score_color(score.overall)}")
    grade_text   = Text(f"  {score.grade}  ", style=f"bold {grade_col}")

    console.print(
        Panel(
            Columns([score_table, overall_text, grade_text], equal=False, expand=False),
            title="[bold white]Quality Score[/]",
            subtitle=f"[italic]{score.summary}[/]",
            border_style=grade_col,
        )
    )


def render_column_table(columns: list[ColumnProfile], show_samples: bool = False) -> None:
    table = Table(
        title="Column Profiles",
        box=box.ROUNDED,
        header_style="bold magenta",
        show_lines=True,
    )

    table.add_column("Column",      style="bold cyan",  no_wrap=True)
    table.add_column("Type",        style="dim",        justify="center")
    table.add_column("Nulls",       justify="right")
    table.add_column("Dupes",       justify="right")
    table.add_column("Unique %",    justify="right")
    table.add_column("Outliers",    justify="right")
    table.add_column("Type ✗",      justify="right")
    if show_samples:
        table.add_column("Samples", style="dim italic")

    for col in columns:
        null_str  = f"[{_pct_color(col.null_pct)}]{col.nulls} ({col.null_pct}%)[/]"
        dupe_str  = f"[{_pct_color(col.duplicate_pct, 30, 70)}]{col.duplicates} ({col.duplicate_pct}%)[/]"
        uniq_str  = f"{col.cardinality_pct}%"
        out_str   = f"[{_pct_color(col.outlier_pct)}]{col.outliers} ({col.outlier_pct}%)[/]" if col.outliers else "[dim]—[/]"
        mis_str   = f"[{_pct_color(col.mismatch_pct)}]{col.type_mismatches} ({col.mismatch_pct}%)[/]" if col.type_mismatches else "[dim]—[/]"

        row = [col.name, col.dtype, null_str, dupe_str, uniq_str, out_str, mis_str]
        if show_samples:
            row.append(", ".join(str(v) for v in col.sample_values))

        table.add_row(*row)

    console.print(table)


def render_issues_summary(columns: list[ColumnProfile]) -> None:
    """Print a focused list of columns that need attention."""
    flagged = [
        c for c in columns
        if c.null_pct > 5 or c.outlier_pct > 5 or c.mismatch_pct > 5
    ]
    if not flagged:
        console.print("[bold green]✔ No critical issues detected.[/]\n")
        return

    console.print(f"\n[bold yellow]⚠  {len(flagged)} column(s) need attention:[/]")
    for c in flagged:
        reasons = []
        if c.null_pct > 5:
            reasons.append(f"nulls {c.null_pct}%")
        if c.outlier_pct > 5:
            reasons.append(f"outliers {c.outlier_pct}%")
        if c.mismatch_pct > 5:
            reasons.append(f"type mismatches {c.mismatch_pct}%")
        console.print(f"  [cyan]{c.name}[/] → {', '.join(reasons)}")
    console.print()
