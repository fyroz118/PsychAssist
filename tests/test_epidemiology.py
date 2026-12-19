import pandas as pd

from psychassist_epidemiology import validate_dataset, build_summary


def _dataset():
    return pd.DataFrame([
        {"period": "2026-Q1", "geography": "Barishal", "age_group": "18-24",
         "sex": "Female", "case_definition": "Defined syndrome A", "case_count": 4,
         "population_denominator": 10000},
        {"period": "2026-Q1", "geography": "Barishal", "age_group": "25-34",
         "sex": "Male", "case_definition": "Defined syndrome A", "case_count": 20,
         "population_denominator": 20000},
    ])


def test_validate_dataset_accepts_required_aggregate_fields():
    clean, issues = validate_dataset(_dataset())
    assert clean is not None
    assert issues == []


def test_validate_dataset_rejects_missing_required_columns():
    clean, issues = validate_dataset(pd.DataFrame([{"period": "2026-Q1"}]))
    assert clean is None
    assert "Missing required columns" in issues[0]


def test_validate_dataset_flags_invalid_counts_and_denominators():
    data = _dataset()
    data.loc[0, "case_count"] = -1
    data.loc[1, "population_denominator"] = 0
    _, issues = validate_dataset(data)
    assert any("invalid or negative" in item for item in issues)
    assert any("non-positive" in item for item in issues)


def test_build_summary_masks_small_cells_and_calculates_crude_rate():
    clean, issues = validate_dataset(_dataset())
    assert clean is not None and issues == []
    summary = build_summary(clean, threshold=5)
    assert pd.isna(summary.loc[summary["age_group"] == "18-24", "display_count"].iloc[0])
    rate = summary.loc[summary["age_group"] == "25-34", "crude_rate_per_100000"].iloc[0]
    assert rate == 100.0
