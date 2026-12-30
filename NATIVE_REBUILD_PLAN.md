# PsychAssist native Android rebuild

## Product direction
Replace the Streamlit/WebView shell with a native Android client. Preserve the existing professional clinical workflow scope and add a substantially expanded mental-health epidemiology workspace. The app remains professional-only, not patient-facing.

## Architecture
- Android: Kotlin, Jetpack Compose, Navigation Compose, Room/SQLite, coroutines.
- Java: Android/Java interoperability where useful; Kotlin remains the primary Android language.
- Python: FastAPI service for shared analysis, future AI retrieval, imports and reporting. Offline-first reference browsing and core local workflows remain on-device.
- Data: Room for local app data and versioned reference content; backend database is separate and optional.
- No WebView dependency.

## Clinical modules to preserve
Patient registry; structured psychiatric history; MSE; screening scales (PHQ-9, GAD-7, ADHD and existing additional scales); clinician-reviewed decision-support prompts; safety-plan documentation; treatment tracking; medication response/adverse-effect/physical monitoring; psychotherapy sessions; appointments; referrals; team handover; reports and PDF/CSV/XLSX export; audit trail; backups.

## Psychiatry reference modules
Medication index; indications and cautions; monitoring; treatment pathways; guideline source catalogue; source/version/review status. Do not publish unverified Bangladesh doses, brands, registration claims or availability.

## Expanded epidemiology workspace
1. Surveillance planning: objectives, event/case definitions, numerator/denominator, reporting unit, frequency, source and data-flow map.
2. Indicator library: counts, proportions, rates, incidence, prevalence, case fatality (where appropriate), service coverage, referral completion, treatment initiation/retention and follow-up indicators.
3. Data ingestion: CSV/XLSX, schema mapping, validation, missingness, duplicates, outliers, date/period checks and provenance.
4. Descriptive analysis: person/place/time, stratification, distributions, trends and cross-tabulations.
5. Rates: denominator validation, person-time support, crude and age-specific rates; direct standardisation only with valid standard population and strata.
6. Outbreak/cluster investigation: alert log, case definition versions, line-list import for appropriately de-identified data, epidemic curve, descriptive summaries, hypotheses, response log and final report structure. No automated causal claims.
7. Surveillance performance: timeliness, completeness, representativeness, stability, acceptability, sensitivity and positive predictive value where measurable.
8. Early warning: transparent threshold rules and signal review; no opaque automated diagnosis or alarm claims.
9. Geography/equity: district/upazila stratification, mapping-ready outputs, missing-geography checks and small-cell suppression.
10. Reporting: reproducible tables, charts, methods, limitations, source/provenance and exportable surveillance briefs.

## Guardrails
No identifiable patient-level datasets in the epidemiology module. Small-cell suppression is a display safeguard, not proof of anonymity. Incidence/prevalence require defensible case definitions and denominators. All clinical and epidemiological outputs require expert review; no medical-device or clinical-validation claim.
