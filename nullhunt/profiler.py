from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd


@dataclass
class ColumnProfile:
    name: str
    dtype: str
    total: int
    nulls: int
    null_pct: float
    duplicates: int
    duplicate_pct: float
    unique: int
    cardinality_pct: float
    outliers: int
    outlier_pct: float
    type_mismatches: int
    mismatch_pct: float
    sample_values: list


@dataclass
class DatasetProfile:
    path: str
    shape: tuple
    total_cells: int
    columns: list[ColumnProfile] = field(default_factory=list)


def _detect_outliers_iqr(series: pd.Series) -> int:
    """Count outliers using IQR method for numeric columns."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return 0
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return int(((series < lower) | (series > upper)).sum())


def _detect_type_mismatches(series: pd.Series) -> int:
    """For object columns, count values that look numeric but are stored as strings."""
    if series.dtype != object:
        return 0
    mismatches = 0
    sample = series.dropna()
    for val in sample:
        try:
            float(str(val))
            mismatches += 1
        except (ValueError, TypeError):
            pass
    if mismatches == len(sample):
        return 0
    return mismatches


def profile_dataset(path: Path, separator: str = ",") -> DatasetProfile:
    """Load a CSV and build a full profile."""
    df = pd.read_csv(path, sep=separator, low_memory=False)
    total = len(df)
    total_cells = total * len(df.columns)

    dataset = DatasetProfile(
        path=str(path),
        shape=(total, len(df.columns)),
        total_cells=total_cells,
    )

    for col in df.columns:
        series = df[col]
        non_null = series.dropna()

        nulls = int(series.isna().sum())
        null_pct = round(nulls / total * 100, 2) if total else 0.0

        dupes = int(series.duplicated(keep=False).sum())
        dupe_pct = round(dupes / total * 100, 2) if total else 0.0

        unique = int(series.nunique())
        cardinality_pct = round(unique / total * 100, 2) if total else 0.0

        outliers = 0
        outlier_pct = 0.0
        if pd.api.types.is_numeric_dtype(series) and len(non_null) > 3:
            outliers = _detect_outliers_iqr(non_null)
            outlier_pct = round(outliers / total * 100, 2)

        mismatches = _detect_type_mismatches(non_null)
        mismatch_pct = round(mismatches / len(non_null) * 100, 2) if len(non_null) else 0.0

        sample = non_null.head(3).tolist()

        dataset.columns.append(
            ColumnProfile(
                name=col,
                dtype=str(series.dtype),
                total=total,
                nulls=nulls,
                null_pct=null_pct,
                duplicates=dupes,
                duplicate_pct=dupe_pct,
                unique=unique,
                cardinality_pct=cardinality_pct,
                outliers=outliers,
                outlier_pct=outlier_pct,
                type_mismatches=mismatches,
                mismatch_pct=mismatch_pct,
                sample_values=sample,
            )
        )

    return dataset
