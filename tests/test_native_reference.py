import pandas as pd

from psychassist_epidemiology import build_summary, reporting_metrics, validate_dataset
from psychassist_native_reference_data import DRUGS, PROTOCOLS, GUIDELINES


def test_native_reference_data_has_expected_sections():
    assert len(DRUGS) >= 24
    assert len(PROTOCOLS) >= 10
    assert len(GUIDELINES) >= 8


def test_drug_entries_have_source_and_url():
    assert all(len(row) >= 7 and row[0] and row[5] and row[6].startswith("https://") for row in DRUGS)


def test_protocol_entries_have_source_and_url():
    assert all(len(row) >= 4 and row[0] and row[2] and row[3].startswith("https://") for row in PROTOCOLS)


def test_guideline_entries_have_source_and_url():
    assert all(len(row) >= 5 and row[0] and row[4].startswith("https://") for row in GUIDELINES)


def sample_data(**extra):
    data = {
        "period": ["2026-W01", "2026-W02"],
        "geography": ["Gazipur", "Gazipur"],
        "age_group": ["18-24", "18-24"],
        "sex": ["Female", "Female"],
        "case_definition": ["PHQ-9 >= 10", "PHQ-9 >= 10"],
        "case_count": [8, 10],
    }
    data.update(extra)
    return pd.DataFrame(data)


def test_duplicate_stratum_is_detected_even_when_counts_differ():
    frame = sample_data(
        period=["2026-W01", "2026-W01"],
        case_count=[8, 9],
    )
    _, issues = validate_dataset(frame)
    assert any("duplicate strata" in issue for issue in issues)


def test_source_is_preserved_as_a_stratum_dimension():
    frame = sample_data(
        period=["2026-W01", "2026-W01"],
        case_count=[8, 9],
        data_source=["Clinic A", "Clinic B"],
        population_denominator=[1000, 1000],
    )
    clean, issues = validate_dataset(frame)
    assert not any("duplicate strata" in issue for issue in issues)
    summary = build_summary(clean)
    assert len(summary) == 2
    assert set(summary["data_source"]) == {"Clinic A", "Clinic B"}


def test_reporting_completeness_and_timeliness():
    frame = sample_data(
        expected_reports=[10, 10],
        received_reports=[9, 8],
        period_end_date=["2026-01-07", "2026-01-14"],
        report_date=["2026-01-10", "2026-01-25"],
    )
    clean, issues = validate_dataset(frame)
    assert not issues
    metrics = reporting_metrics(clean, on_time_days=7)
    assert metrics["completeness_percent"] == 85.0
    assert metrics["on_time_percent"] == 50.0
    assert metrics["median_reporting_delay_days"] == 7.0


def test_invalid_reporting_fields_are_flagged():
    frame = sample_data(expected_reports=[5, 5], received_reports=[6, -1])
    _, issues = validate_dataset(frame)
    assert any("Reporting completeness fields" in issue for issue in issues)
