from __future__ import annotations

from dataclasses import dataclass

from .profiler import DatasetProfile


@dataclass
class QualityScore:
    overall: float          
    null_score: float
    duplicate_score: float
    outlier_score: float
    mismatch_score: float
    grade: str
    summary: str


def _grade(score: float) -> tuple[str, str]:
    if score >= 90:
        return "A", "Excellent — production ready"
    elif score >= 75:
        return "B", "Good — minor issues to address"
    elif score >= 60:
        return "C", "Fair — clean before modeling"
    elif score >= 40:
        return "D", "Poor — significant quality issues"
    else:
        return "F", "Critical — dataset needs major cleaning"


def compute_score(profile: DatasetProfile) -> QualityScore:
    """
    Scores each dimension 0–100, then computes weighted overall.
    Weights: nulls 35%, duplicates 25%, outliers 20%, mismatches 20%
    """
    if not profile.columns:
        return QualityScore(0, 0, 0, 0, 0, "F", "Empty dataset")

    total = profile.shape[0]

    # average null % across columns → penalty
    avg_null_pct = sum(c.null_pct for c in profile.columns) / len(profile.columns)
    null_score = max(0.0, 100 - avg_null_pct * 2)

    # row-level duplicate ratio (use first column as proxy for full-row dupes)
    total_duped_rows = sum(
        1 for i in range(total)
        if any(c.duplicates > 0 for c in profile.columns)
    )
    # simpler: average duplicate % across cols
    avg_dupe_pct = sum(c.duplicate_pct for c in profile.columns) / len(profile.columns)
    duplicate_score = max(0.0, 100 - avg_dupe_pct)

    # outlier score (only numeric cols)
    numeric_cols = [c for c in profile.columns if c.outliers >= 0 and c.outlier_pct > 0]
    if numeric_cols:
        avg_outlier_pct = sum(c.outlier_pct for c in numeric_cols) / len(numeric_cols)
        outlier_score = max(0.0, 100 - avg_outlier_pct * 3)
    else:
        outlier_score = 100.0

    # mismatch score
    avg_mismatch_pct = sum(c.mismatch_pct for c in profile.columns) / len(profile.columns)
    mismatch_score = max(0.0, 100 - avg_mismatch_pct * 2)

    overall = (
        null_score * 0.35
        + duplicate_score * 0.25
        + outlier_score * 0.20
        + mismatch_score * 0.20
    )
    overall = round(overall, 1)

    grade, summary = _grade(overall)

    return QualityScore(
        overall=overall,
        null_score=round(null_score, 1),
        duplicate_score=round(duplicate_score, 1),
        outlier_score=round(outlier_score, 1),
        mismatch_score=round(mismatch_score, 1),
        grade=grade,
        summary=summary,
    )
