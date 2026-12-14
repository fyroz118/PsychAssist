# PsychAssist — Clinical Assessment Prototype

PsychAssist is an early-stage Streamlit prototype for structured psychiatric assessment workflows, screening-scale scoring, clinical notes, treatment tracking, follow-up, reporting, and basic service-level summaries.

**Clinical safety:** PsychAssist is not a validated diagnostic instrument, production clinical information system, or approved medical device. Its outputs are decision-support aids only. A qualified clinician must independently assess and verify all findings. Do not use its scores as the sole basis for diagnosis, triage, prescribing, or emergency decisions.

## Features

- Structured psychiatric assessment and report generation
- Symptom-based syndrome support and differential prompts
- PHQ-9, GAD-7, ADHD and additional screening-scale pages
- Clinical notes, treatment tracking and follow-up
- Patient history, audit log, trends and service-level summaries
- PDF, CSV and Excel export; local SQLite backup and restore
- Optional PostgreSQL database connection
- Optional secret-based sign-in for hosted deployments

## Status and deployment safety

This is a prototype, not a production-ready clinical product. Local development defaults to SQLite without sign-in and should use synthetic or de-identified data only.

For every hosted deployment, set `[app] require_auth = true` and configure individual `[auth.users]` credentials in Streamlit secrets. Never commit real secrets or use a publicly accessible unauthenticated deployment with identifiable patient data.

The optional Fernet feature encrypts handwritten-note payloads only. It does not encrypt every patient field, the database file, or downloaded exports. A full role-based access-control system, independent security assessment, clinical validation, and regulatory review are not yet complete.

See [SECURITY.md](SECURITY.md), [COMMERCIAL_READINESS.md](COMMERCIAL_READINESS.md), and [setup.md](setup.md) before any pilot or commercial use.

## Run locally

```bash
pip install -r requirements.txt
streamlit run PsychAssist_streamlit.py
```

## Tests

```bash
pip install -r requirements.txt pytest
python -m py_compile PsychAssist_streamlit.py
pytest -q
```

## Repository structure

- `PsychAssist_streamlit.py` — Streamlit application
- `tests/` — automated tests
- `.streamlit/secrets.toml.example` — configuration template; never put real credentials here
- `SECURITY.md` — current security limitations and minimum safeguards
- `COMMERCIAL_READINESS.md` — product and commercial-readiness roadmap
- `USER_GUIDE.md` — user workflow guide
- `setup.md` — local and hosted setup instructions

## Current limitations

- Local SQLite data can be lost if the host's filesystem is ephemeral or the app is redeployed.
- Hosted authentication must be explicitly enabled and configured.
- There is no complete role-based access-control system.
- Handwritten-note encryption does not encrypt all patient records or exports.
- PostgreSQL support requires integration testing and migration validation before production use.
- The drug-interaction reference is curated and non-exhaustive.
- Clinical logic and screening-scale implementations require qualified review and rights/licensing checks.

## Licence and third-party rights

No open-source licence is currently granted for this repository. All rights in original project materials are reserved by their respective owners, subject to third-party software, instrument, content, and data rights. Contact the repository owner for commercial licensing discussions. This notice does not claim ownership of third-party materials.
