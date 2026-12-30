# PsychAssist native Android alpha

## Implemented in this branch
- Kotlin + Jetpack Compose Android shell with native navigation.
- Room/SQLite local database and data access layer.
- Seeded local generic psychotropic reference entries and treatment pathway summaries.
- Searchable medication and treatment reference screens.
- Aggregate mental-health epidemiology register with validation for required fields, counts and denominators.
- Local aggregate observations, descriptive totals and per-observation crude rate display.
- Local clinical note capture using a local patient code.
- PHQ-9 and GAD-7 scoring interfaces with screening-only caveats.
- Guideline source catalogue.
- Python FastAPI service with epidemiology validation and summary endpoints.
- GitHub Actions workflow to build a debug APK.

## Not yet implemented
This is an early alpha, not a complete port of the previous Streamlit application. The following are still required:
- Full structured psychiatric history, MSE, risk assessment and safety-plan workflows.
- Full treatment tracker, medication review, psychotherapy, appointments, referrals and handover.
- Full previous screening tool set and validated local-language versions.
- Epidemiology CSV/XLSX import, schema mapping, missing-data/duplicate/outlier review, stratified cross-tabs, time-series charts, age standardisation, confidence intervals, outbreak/cluster workspace, surveillance system evaluation, GIS maps and report generation.
- Local database encryption strategy, authentication, roles, audit trail, backup/restore, retention and deletion workflows.
- Automated tests, accessibility review and device testing.

## Clinical and privacy status
Not for real patient records. No clinical validation, regulatory assessment, security review or institutional approval has been completed. Reference summaries are educational decision-support prompts, not prescribing instructions. Verify current Bangladesh DGDA-approved product information and local guidelines before clinical use. Epidemiology module is designed for aggregate data only; small-cell suppression is not a guarantee of anonymity.
