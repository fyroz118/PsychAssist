"""Core aggregate mental-health epidemiology calculations.

Only approved aggregate or appropriately de-identified datasets should be
processed. This module does not ingest patient-level clinical records.
"""
from __future__ import annotations
from typing import Any
import pandas as pd

REQUIRED = ["period", "geography", "age_group", "sex", "case_definition", "case_count"]
GROUPS = ["period", "geography", "age_group", "sex", "case_definition"]

def validate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    frame = pd.DataFrame(records)
    missing = [c for c in REQUIRED if c not in frame.columns]
    if missing:
        return {"valid": False, "errors": [f"Missing columns: {', '.join(missing)}"], "rows": len(frame)}
    errors: list[str] = []
    if frame.empty:
        errors.append("Dataset is empty.")
    for col in REQUIRED[:-1]:
        blank = frame[col].isna() | frame[col].astype("string").str.strip().eq("")
        if blank.any():
            errors.append(f"{col}: {int(blank.sum())} missing values.")
    frame["case_count"] = pd.to_numeric(frame["case_count"], errors="coerce")
    bad = frame["case_count"].isna() | (frame["case_count"] < 0) | (frame["case_count"] % 1 != 0)
    if bad.any():
        errors.append(f"case_count: {int(bad.sum())} invalid count values.")
    if "population_denominator" in frame:
        frame["population_denominator"] = pd.to_numeric(frame["population_denominator"], errors="coerce")
        bad_den = frame["population_denominator"].notna() & (frame["population_denominator"] <= 0)
        if bad_den.any():
            errors.append(f"population_denominator: {int(bad_den.sum())} non-positive values.")
    dupes = int(frame.duplicated(GROUPS, keep=False).sum())
    if dupes:
        errors.append(f"{dupes} rows have duplicate stratum keys; reconcile before aggregation.")
    return {"valid": not errors, "errors": errors, "rows": len(frame),
            "columns": list(frame.columns), "duplicate_rows": dupes}

def summarize(records: list[dict[str, Any]], suppression_threshold: int = 5) -> dict[str, Any]:
    check = validate_records(records)
    if not check["valid"]:
        raise ValueError("; ".join(check["errors"]))
    frame = pd.DataFrame(records)
    frame["case_count"] = pd.to_numeric(frame["case_count"])
    grouped = frame.groupby(GROUPS, dropna=False, as_index=False)["case_count"].sum()
    grouped["suppressed"] = grouped["case_count"] < suppression_threshold
    grouped["display_count"] = grouped["case_count"].where(~grouped["suppressed"], None)
    if "population_denominator" in frame:
        den = frame.groupby(GROUPS, dropna=False, as_index=False)["population_denominator"].sum(min_count=1)
        grouped = grouped.merge(den, on=GROUPS, how="left")
        grouped["crude_rate_per_100000"] = (
            grouped["case_count"] / grouped["population_denominator"] * 100000
        ).where(grouped["population_denominator"] > 0)
    return {"quality": check, "suppression_threshold": suppression_threshold,
            "measure_warning": "A crude rate is not automatically incidence or prevalence. Confirm numerator, denominator, case definition and observation period.",
            "summary": grouped.astype(object).where(pd.notna(grouped), None).to_dict(orient="records")}
