"""Aggregate mental-health epidemiology workspace.

Analyses institution-approved aggregate datasets in memory. It does not accept
patient-level identifiers or calculate epidemiological measures unless the
case definition, observation period and denominator support the measure.
"""
from __future__ import annotations

REQUIRED_COLUMNS = (
    "period", "geography", "age_group", "sex", "case_definition", "case_count"
)
OPTIONAL_COLUMNS = (
    "population_denominator", "data_source", "expected_reports",
    "received_reports", "period_end_date", "report_date",
)


def validate_dataset(frame):
    """Return (clean_frame, issues); never silently repair source data."""
    import pandas as pd

    issues = []
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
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

    for column in ("case_count", "population_denominator", "expected_reports", "received_reports"):
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    count = data["case_count"]
    if count.isna().any() or (count.dropna() < 0).any():
        issues.append(f"case_count: {int((count.isna() | (count < 0)).sum())} invalid or negative value(s).")
    if (count.dropna() % 1 != 0).any():
        issues.append(f"case_count: {int((count.dropna() % 1 != 0).sum())} non-integer value(s).")

    if "population_denominator" in data.columns:
        denominator = data["population_denominator"]
        bad = denominator.notna() & (denominator <= 0)
        if bad.any():
            issues.append(f"population_denominator: {int(bad.sum())} non-positive value(s).")
        exceeds = count.notna() & denominator.notna() & (count > denominator)
        if exceeds.any():
            issues.append(f"{int(exceeds.sum())} row(s) have case_count greater than denominator; review definitions.")

    if {"expected_reports", "received_reports"}.issubset(data.columns):
        expected, received = data["expected_reports"], data["received_reports"]
        invalid = (
            expected.isna() | received.isna() | (expected < 0) | (received < 0)
            | (expected % 1 != 0) | (received % 1 != 0) | (received > expected)
        )
        if invalid.any():
            issues.append(
                f"Reporting completeness fields: {int(invalid.sum())} row(s) have missing, "
                "negative, fractional or received-greater-than-expected values."
            )
    elif "expected_reports" in data.columns or "received_reports" in data.columns:
        issues.append("Provide both expected_reports and received_reports to calculate completeness.")

    for column in ("period_end_date", "report_date"):
        if column in data.columns:
            parsed = pd.to_datetime(data[column], errors="coerce")
            invalid = data[column].notna() & data[column].astype("string").str.strip().ne("") & parsed.isna()
            if invalid.any():
                issues.append(f"{column}: {int(invalid.sum())} unparseable date value(s).")
            data[column] = parsed.dt.date

    if {"period_end_date", "report_date"}.issubset(data.columns):
        invalid_delay = data["period_end_date"].notna() & data["report_date"].notna() & (
            data["report_date"] < data["period_end_date"]
        )
        if invalid_delay.any():
            issues.append(f"report_date precedes period_end_date in {int(invalid_delay.sum())} row(s).")

    # A stratum is identified by its dimensions, not by its observed count.
    # Keep data_source as a dimension where supplied to avoid collapsing streams.
    duplicate_keys = ["period", "geography", "age_group", "sex", "case_definition"]
    if "data_source" in data.columns:
        duplicate_keys.append("data_source")
    duplicate = data.duplicated(subset=duplicate_keys, keep=False)
    if duplicate.any():
        issues.append(
            f"{int(duplicate.sum())} row(s) belong to duplicate strata; reconcile before aggregation."
        )
    return data, issues


def build_summary(frame, threshold=5):
    """Summarise counts and optional crude rates; preserve source strata."""
    import pandas as pd

    data = frame.copy()
    data["case_count"] = pd.to_numeric(data["case_count"], errors="coerce")
    keys = ["period", "geography", "age_group", "sex", "case_definition"]
    if "data_source" in data.columns:
        keys.append("data_source")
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


def reporting_metrics(frame, on_time_days=7):
    """Return reporting completeness and timeliness only when source fields exist."""
    import pandas as pd

    result = {}
    if {"expected_reports", "received_reports"}.issubset(frame.columns):
        expected = pd.to_numeric(frame["expected_reports"], errors="coerce")
        received = pd.to_numeric(frame["received_reports"], errors="coerce")
        total_expected, total_received = expected.sum(), received.sum()
        result["expected_reports"] = int(total_expected)
        result["received_reports"] = int(total_received)
        result["completeness_percent"] = (
            float(total_received / total_expected * 100) if total_expected > 0 else None
        )
    if {"period_end_date", "report_date"}.issubset(frame.columns):
        end = pd.to_datetime(frame["period_end_date"], errors="coerce")
        reported = pd.to_datetime(frame["report_date"], errors="coerce")
        valid = end.notna() & reported.notna() & (reported >= end)
        delays = (reported[valid] - end[valid]).dt.days
        result["reports_with_dates"] = int(valid.sum())
        result["median_reporting_delay_days"] = (
            float(delays.median()) if len(delays) else None
        )
        result["on_time_percent"] = (
            float((delays <= on_time_days).mean() * 100) if len(delays) else None
        )
        result["on_time_threshold_days"] = int(on_time_days)
    return result


def render_epidemiology_page(st, pd):
    """Render aggregate-data quality, reporting performance and descriptive analysis."""
    st.title("Mental Health Epidemiology")
    st.caption(
        "For approved aggregate or appropriately de-identified institutional datasets. "
        "Patient-level identifiable records are not supported."
    )
    st.warning(
        "Do not upload names, patient IDs, contact details, free-text clinical notes, "
        "or row-level identifiable records. Obtain institutional ethics, privacy and "
        "governance approval before using any dataset."
    )
    st.markdown(
        "**Required columns:** `period`, `geography`, `age_group`, `sex`, "
        "`case_definition`, `case_count`. "
        "**Optional:** `population_denominator`, `data_source`, "
        "`expected_reports`, `received_reports`, `period_end_date`, `report_date`. "
        "One row should represent one unique aggregate stratum (and data source, if supplied)."
    )
    uploaded = st.file_uploader(
        "Upload approved aggregate dataset", type=["csv", "xlsx"], key="epi_aggregate_upload"
    )
    if uploaded is None:
        st.info("Upload a dataset to inspect data quality, reporting performance and descriptive summaries.")
        return
    try:
        source = pd.read_csv(uploaded) if uploaded.name.lower().endswith(".csv") else pd.read_excel(uploaded)
    except Exception as exc:
        st.error("Could not read the file. Check its format and spreadsheet support.")
        st.caption(str(exc))
        return

    clean, issues = validate_dataset(source)
    st.subheader("Data quality review")
    st.metric("Rows uploaded", len(source))
    if issues:
        for issue in issues:
            st.warning(issue)
    else:
        st.success("Basic structural checks passed. This does not validate case definitions or source accuracy.")
    if clean is None:
        return
    blocking = (
        clean["case_count"].isna().any()
        or (clean["case_count"].dropna() < 0).any()
        or (clean["case_count"].dropna() % 1 != 0).any()
        or clean[list(REQUIRED_COLUMNS)].isna().any().any()
        or clean[list(REQUIRED_COLUMNS)].apply(
            lambda col: col.astype("string").str.strip().eq("").any()
        ).any()
        or any("duplicate strata" in issue for issue in issues)
    )
    if "population_denominator" in clean.columns:
        blocking = blocking or (clean["population_denominator"].dropna() <= 0).any()
    if {"expected_reports", "received_reports"}.issubset(clean.columns):
        for col in ("expected_reports", "received_reports"):
            values = clean[col]
            blocking = blocking or values.isna().any() or (values < 0).any() or (values % 1 != 0).any()
        blocking = blocking or (clean["received_reports"] > clean["expected_reports"]).any()
    if any("unparseable date" in issue or "report_date precedes" in issue for issue in issues):
        blocking = True
    if blocking:
        st.error("Resolve blocking data-quality issues before analysis.")
        return

    st.subheader("Reporting completeness and timeliness")
    metrics = reporting_metrics(clean)
    if not metrics:
        st.info(
            "These metrics need optional reporting fields. Add expected_reports and received_reports "
            "for completeness; add period_end_date and report_date for timeliness."
        )
    else:
        cols = st.columns(4)
        labels = [
            ("Completeness", "completeness_percent", "%"),
            ("On-time reports", "on_time_percent", "%"),
            ("Median delay", "median_reporting_delay_days", " days"),
            ("Reports with dates", "reports_with_dates", ""),
        ]
        shown = 0
        for label, key, suffix in labels:
            if key in metrics:
                value = metrics[key]
                display = "Not calculable" if value is None else f"{value:.1f}{suffix}" if isinstance(value, float) else f"{value}{suffix}"
                cols[shown % 4].metric(label, display)
                shown += 1
        if "expected_reports" in metrics:
            st.caption(
                f"Received {metrics['received_reports']} of {metrics['expected_reports']} expected reports. "
                "Completeness is based on the supplied reporting-unit counts."
            )
        if "on_time_percent" in metrics:
            st.caption(
                f"On-time threshold: within {metrics['on_time_threshold_days']} days after period end. "
                "Timeliness is calculable only for rows with valid dates."
            )

    threshold = st.number_input(
        "Small-cell display suppression threshold", min_value=2, max_value=20, value=5
    )
    summary = build_summary(clean, threshold=int(threshold))
    st.subheader("Descriptive summary")
    st.metric("Aggregate strata", len(summary))
    display_columns = [
        col for col in [
            "period", "geography", "age_group", "sex", "case_definition", "data_source",
            "display_count", "population_denominator", "crude_rate_per_100000"
        ] if col in summary.columns
    ]
    st.dataframe(summary[display_columns], use_container_width=True, hide_index=True)
    st.caption(
        "Counts below the threshold are masked in the displayed count column. "
        "Suppression alone does not guarantee anonymity; assess complementary suppression, "
        "linkage and re-identification risk before sharing."
    )
    if summary["period"].nunique() > 1:
        trend = summary.groupby("period", as_index=False)["case_count"].sum()
        st.subheader("Reported aggregate counts by period")
        st.line_chart(trend.set_index("period")["case_count"])
        st.caption(
            "Reported counts are not automatically incidence or prevalence trends. "
            "Review access, reporting completeness, case definitions and denominator changes."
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
        "Rates are crude rates per 100,000 only when a valid positive denominator is supplied. "
        "Do not label them incidence or prevalence unless numerator, observation period, "
        "case definition and denominator support that measure. Age standardisation, "
        "confidence intervals and outbreak thresholds are not calculated by this prototype."
    )
