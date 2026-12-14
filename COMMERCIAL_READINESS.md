# PsychAssist — Commercial Readiness Plan

## Product status

PsychAssist is an early-stage, working Streamlit prototype for psychiatric assessment workflows, screening-scale scoring, clinical note capture, treatment tracking, follow-up, reporting, and basic service-level summaries.

It is not a production-ready clinical information system, validated diagnostic instrument, or approved medical device. Outputs require review by qualified clinicians and must not replace clinical judgement.

## Current technical baseline

- Python and Streamlit application.
- SQLite by default; optional PostgreSQL connection.
- Optional sign-in using credentials held in Streamlit secrets.
- Optional Fernet encryption for handwritten-note payloads only.
- CSV and Excel exports and local database backup/restore.
- Basic automated scoring tests and GitHub Actions CI.

## Required before a paid pilot

### Product and clinical
- Define intended users, use cases, exclusions, and clinical workflow.
- Have each clinical rule, score interpretation, emergency message, and generated report reviewed by qualified psychiatrists.
- Verify the permissions and licensing terms for every included screening scale, questionnaire, diagnostic classification, and item wording.
- Add versioning and references for clinical rules and instrument versions.
- Conduct usability testing with representative clinicians using synthetic data.
- Make clear that screening scores are not diagnoses and risk scores are not substitutes for a full risk assessment.

### Security and privacy
- Require authentication on every hosted deployment.
- Implement individual accounts, role-based permissions, and secure account lifecycle management.
- Protect all patient data in transit and at rest, including database backups and exports.
- Review access controls, session handling, secrets management, audit integrity, deletion, retention, and incident response.
- Complete a threat model and independent security assessment.
- Obtain Bangladesh-specific legal advice before processing identifiable health information.

### Engineering and operations
- Verify PostgreSQL compatibility and migrations against a real test database.
- Add automated tests for database operations, report generation, exports, backup/restore, authentication, and permissions.
- Add structured error reporting, monitoring, backup verification, and recovery procedures.
- Pin and scan dependencies; establish release/versioning practices.
- Separate development, staging, and production environments.

## Commercial models to evaluate

1. Technical-development partnership.
2. Non-exclusive or exclusive licence.
3. Pilot deployment with a clinic or mental-health service.
4. Full acquisition after technical, legal, and clinical due diligence.

No valuation or regulatory-compliance claim should be made until scope, ownership, third-party licences, validation evidence, and operating costs have been reviewed.

## Recommended next milestone

Build a secure demonstration using synthetic data, obtain an independent code review, and interview 5–10 clinicians or mental-health service operators before funding a larger build.
