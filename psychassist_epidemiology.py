"""Aggregate mental-health epidemiology workspace.

This prototype analyses institution-approved aggregate or de-identified
CSV/XLSX datasets in memory. It does not query or export identifiable
clinical records and does not calculate incidence/prevalence without a
valid population denominator and documented case definition.
"""
from __future__ import annotations

REQUIRED_COLUMNS = (
    "period", "geography", "age_group", "sex", "case_definition", "case_count"
)
OPTIONAL_COLUMNS = ("population_denominator", "data_source")


def validate_dataset(frame):
    """Return (clean_frame, issues) without silently repairing source data."""
    import pandas as pd

    issues = []
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        return None, ["Missing required columns: " + ", ".join(missing)]
    data = frame.copy()
    if data.empty:
        return None, ["The uploaded dataset is empty."]
    for column in REQUIRED_COLUMNS:
        data[column] = data[column].astype("string").str.strip()
        blank = data[column].isna() | data[column].eq("")
        if blank.any():
            issues.append(f"{column}: {int(blank.sum())} missing/blank value(s).")
    data["case_count"] = pd.to_numeric(data["case_count"], errors="coerce")
    invalid_count = data["case_count"].isna() | (data["case_count"] < 0)
    if invalid_count.any():
        issues.append(f"case_count: {int(invalid_count.sum())} invalid or negative value(s).")
    fractional = data["case_count"].notna() & (data["case_count"] % 1 != 0)
    if fractional.any():
        issues.append(f"case_count: {int(fractional.sum())} non-integer value(s).")
    if "population_denominator" in data.columns:
        data["population_denominator"] = pd.to_numeric(
            data["population_denominator"], errors="coerce"
        )
        bad_denominator = data["population_denominator"].notna() & (
            data["population_denominator"] <= 0
        )
        if bad_denominator.any():
            issues.append(
                f"population_denominator: {int(bad_denominator.sum())} non-positive value(s)."
            )
        exceeds = (
            data["case_count"].notna()
            & data["population_denominator"].notna()
            & (data["case_count"] > data["population_denominator"])
        )
        if exceeds.any():
            issues.append(
                f"{int(exceeds.sum())} row(s) have case_count greater than denominator; review definitions."
            )
    duplicate_keys = list(REQUIRED_COLUMNS)
    if "data_source" in data.columns:
        duplicate_keys.append("data_source")
    duplicate_count = int(data.duplicated(subset=duplicate_keys, keep=False).sum())
    if duplicate_count:
        issues.append(
            f"{duplicate_count} row(s) belong to duplicate grouping keys; check before aggregation."
        )
    return data, issues


def suppress_small_cells(frame, threshold=5):
    """Mask small counts for display; this is not a complete de-identification guarantee."""
    result = frame.copy()
    if "case_count" in result.columns:
        result.loc[result["case_count"] < threshold, "case_count"] = pd.NA
    return result


def build_summary(frame, threshold=5):
    """Create display-safe counts and optional crude rates per 100,000."""
    import pandas as pd

    data = frame.copy()
    data["case_count"] = pd.to_numeric(data["case_count"], errors="coerce")
    keys = ["period", "geography", "age_group", "sex", "case_definition"]
    summary = data.groupby(keys, dropna=False, as_index=False)["case_count"].sum()
    summary["display_count"] = summary["case_count"].where(
        summary["case_count"] >= threshold, pd.NA
    )
    if "population_denominator" in data.columns:
        denominator = data.groupby(keys, dropna=False, as_index=False)[
            "population_denominator"
        ].sum(min_count=1)
        summary = summary.merge(denominator, on=keys, how="left")
        valid = (
            summary["population_denominator"].notna()
            & (summary["population_denominator"] > 0)
            & summary["case_count"].notna()
        )
        summary["crude_rate_per_100000"] = pd.NA
        summary.loc[valid, "crude_rate_per_100000"] = (
            summary.loc[valid, "case_count"]
            / summary.loc[valid, "population_denominator"] * 100000
        )
    return summary


def render_epidemiology_page(st, pd):
    """Render an in-memory aggregate-data analysis workflow in Streamlit."""
    st.title("Mental Health Epidemiology")
    st.caption(
        "For approved aggregate or appropriately de-identified institutional datasets. "
        "This page does not extract or transmit patient-level clinical records."
    )
    st.warning(
        "Do not upload names, patient IDs, contact details, free-text clinical notes, "
        "or row-level identifiable records. Use an institution-approved dataset and "
        "complete required ethics, privacy and governance reviews first."
    )
    st.markdown(
        "**CSV/XLSX data dictionary:** required columns: "
        "`period`, `geography`, `age_group`, `sex`, `case_definition`, "
        "`case_count`. Optional: `population_denominator`, `data_source`. "
        "Each row should represent one aggregate stratum."
    )
    uploaded = st.file_uploader(
        "Upload approved aggregate dataset", type=["csv", "xlsx"], key="epi_aggregate_upload"
    )
    if uploaded is None:
        st.info("Upload a dataset to inspect data quality and generate descriptive summaries.")
        return
    try:
        if uploaded.name.lower().endswith(".csv"):
            source = pd.read_csv(uploaded)
        else:
            source = pd.read_excel(uploaded)
    except Exception as exc:
        st.error("Could not read the file. Check its format and required spreadsheet support.")
        st.caption(str(exc))
        return
    from psychassist_epidemiology import REQUIRED_COLUMNS, validate_dataset, build_summary

    clean, issues = validate_dataset(source)
    st.subheader("Data quality review")
    st.metric("Rows uploaded", len(source))
    if issues:
        for issue in issues:
            st.warning(issue)
    else:
        st.success("Basic structural checks passed. This is not a validation of the case definition or source data.")
    if clean is None:
        return
    if clean["case_count"].isna().any() or (clean["case_count"] < 0).any():
        st.error("Resolve invalid case counts before analysis.")
        return
    if (clean["case_count"].dropna() % 1 != 0).any():
        st.error("Case counts must be whole numbers. Resolve fractional counts before analysis.")
        return
    if any("duplicate grouping keys" in issue for issue in issues):
        st.error("Duplicate grouping rows must be reconciled before aggregation to avoid double-counting.")
        return
    if clean[list(REQUIRED_COLUMNS)].isna().any().any() or clean[list(REQUIRED_COLUMNS)].apply(
        lambda col: col.astype("string").str.strip().eq("").any()
    ).any():
        st.error("Resolve missing required fields before analysis.")
        return
    if "population_denominator" in clean.columns:
        if (clean["population_denominator"].dropna() <= 0).any():
            st.error("Resolve non-positive denominators before rate calculations.")
            return
    threshold = st.number_input(
        "Small-cell display suppression threshold", min_value=2, max_value=20, value=5
    )
    summary = build_summary(clean, threshold=int(threshold))
    st.subheader("Descriptive summary")
    st.metric("Aggregate strata", len(summary))
    display_columns = [
        col for col in [
            "period", "geography", "age_group", "sex", "case_definition",
            "display_count", "population_denominator", "crude_rate_per_100000"
        ] if col in summary.columns
    ]
    st.dataframe(summary[display_columns], use_container_width=True, hide_index=True)
    st.caption(
        "Counts below the selected threshold are masked in the display. "
        "Suppression alone does not guarantee anonymity; assess linkage and re-identification risk."
    )
    if summary["period"].nunique() > 1:
        trend = summary.groupby("period", as_index=False)["case_count"].sum()
        st.subheader("Reported aggregate counts by period")
        st.line_chart(trend.set_index("period")["case_count"])
        st.caption(
            "A change in reported counts is not necessarily a change in population incidence. "
            "Consider access, reporting completeness, case definitions and denominator changes."
        )
    st.subheader("Stratified distributions")
    c1, c2 = st.columns(2)
    with c1:
        st.write("By geography")
        st.bar_chart(summary.groupby("geography")["case_count"].sum())
        st.write("By age group")
        st.bar_chart(summary.groupby("age_group")["case_count"].sum())
    with c2:
        st.write("By sex")
        st.bar_chart(summary.groupby("sex")["case_count"].sum())
        st.write("By case definition")
        st.bar_chart(summary.groupby("case_definition")["case_count"].sum())
    csv = summary.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download descriptive summary (CSV)", csv,
        file_name="psychassist_epidemiology_summary.csv", mime="text/csv"
    )
    st.info(
        "Rates are crude rates per 100,000 only when a positive denominator is supplied. "
        "Do not label them incidence or prevalence unless the numerator, observation period, "
        "case definition and denominator support that measure."
    )
