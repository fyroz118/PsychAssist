import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from app.epidemiology import validate_records, summarize

def sample():
    return [
        {"period":"2026-W01","geography":"Dhaka","age_group":"18-29","sex":"All","case_definition":"New depression diagnosis","case_count":12,"population_denominator":10000,"data_source":"Clinic aggregate"},
        {"period":"2026-W01","geography":"Chattogram","age_group":"18-29","sex":"All","case_definition":"New depression diagnosis","case_count":7,"population_denominator":8000,"data_source":"Clinic aggregate"},
    ]

def test_valid_aggregate_records():
    assert validate_records(sample())["valid"] is True

def test_rejects_negative_count():
    rows=sample()
    rows[0]["case_count"]=-1
    assert validate_records(rows)["valid"] is False

def test_rejects_missing_required_column():
    rows=sample()
    for row in rows: row.pop("case_definition")
    assert validate_records(rows)["valid"] is False

def test_duplicate_strata_are_flagged():
    rows=sample()
    rows.append(dict(rows[0]))
    assert validate_records(rows)["duplicate_rows"] == 2

def test_summary_calculates_crude_rate():
    result=summarize(sample(), suppression_threshold=5)
    dhaka = next(row for row in result["summary"] if row["geography"] == "Dhaka")
    assert dhaka["crude_rate_per_100000"] == pytest.approx(120.0)

def test_small_cells_are_suppressed():
    rows = sample()
    rows[0]["case_count"] = 7
    result = summarize(rows, suppression_threshold=8)
    dhaka = next(x for x in result["summary"] if x["geography"] == "Dhaka")
    assert dhaka["display_count"] is None
