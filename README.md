# nullhunt 🔍

Fast, minimal data quality profiler for CSV datasets. No config files, no YAML, no bloat.

## Install

```bash
git clone (https://github.com/Akram-ii/nullhunt.git)
cd nullhunt
pip install -e .
```
## Usage

```bash
# Full profile
nullhunt profile data.csv

# With sample values per column
nullhunt profile data.csv --samples

# Only show problematic columns
nullhunt profile data.csv --issues

# Custom separator (TSV)
nullhunt profile data.tsv --sep $'\t'

# Quick score only
nullhunt score data.csv
```

## What it checks

| Check | How |
|---|---|
| **Nulls** | Count + % per column |
| **Duplicates** | Flagged values per column |
| **Outliers** | IQR method (numeric cols only) |
| **Type mismatches** | Numeric-looking strings in object cols |
| **Cardinality** | Unique value ratio |

## Quality Score

Weighted score out of 100:

- Nulls × 35%
- Duplicates × 25%
- Outliers × 20%
- Type mismatches × 20%

Grades: **A** (≥90) · **B** (≥75) · **C** (≥60) · **D** (≥40) · **F** (<40)

## 📄 License
This project is licensed under Apache License Version 2.0. See the LICENSE file for details.