# PsychAssist — Mental Health Clinical & Epidemiological Information System

PsychAssist is an early-stage, professional-only B2B Streamlit prototype for psychiatrists, doctors, clinical psychologists, epidemiologists, public-health professionals and mental-health institutions. Its two intended pillars are specialty clinical workflows and institution-approved mental-health epidemiology. It is not a patient-facing application.

**Clinical safety:** PsychAssist is not a validated diagnostic instrument, production clinical information system, or approved medical device. Its outputs are decision-support and documentation aids only. A qualified clinician must independently assess and verify all findings. Do not use its scores as the sole basis for diagnosis, triage, prescribing, admission or emergency decisions.

## Features

- Structured psychiatric assessment and report generation
- Psychiatric history: presenting complaint, HPI, past psychiatric, medical, family, developmental, personal/social, premorbid and substance-use history
- Structured mental status examination (MSE)
- PHQ-9, GAD-7, ADHD and additional screening-scale pages
- Safety-plan documentation: warning signs, coping, supports, means-safety steps and escalation plan
- Treatment tracker plus medication response, adherence, adverse-effect and physical/metabolic monitoring reviews
- Psychotherapy session summaries, goals, interventions, progress and between-session tasks
- Appointment scheduling, referrals and multidisciplinary handover records
- Patient history, audit log, trends, follow-up and aggregate service analytics
- PDF, CSV and Excel export; local SQLite backup and restore
- Existing optional PostgreSQL/Supabase database connection is retained

## Status and deployment safety

This is a prototype, not a production-ready clinical product. Local development should use synthetic or de-identified data only.

The new workflow tables are additive and are created in the database already configured by the application. No new database credentials or connection settings are required. Existing Supabase/PostgreSQL connection configuration has not been changed.

For every hosted deployment, set `[app] require_auth = true` and configure individual `[auth.users]` credentials in Streamlit secrets. Never commit real secrets or use a publicly accessible unauthenticated deployment with identifiable patient data.

**Important limitations remain:** authentication does not provide clinician-level or patient-level data isolation; the app does not yet have full role-based access controls; the optional Fernet feature encrypts handwritten-note payloads only, not every patient field, database backups or exports. Team handovers and psychotherapy summaries are therefore not appropriate for real patient records in this prototype. Do not enter identifiable patient information until privacy, security, legal and clinical reviews are completed.

The safety-plan screen is a documentation aid, not an emergency response service. Imminent danger requires immediate in-person assessment and local emergency procedures. Clinical templates, monitoring prompts, screening instruments and medication-related content require qualified review and rights/licensing checks.

See [SECURITY.md](SECURITY.md), [COMMERCIAL_READINESS.md](COMMERCIAL_READINESS.md), and [setup.md](setup.md) before any pilot or commercial use.

## Run locally

```bash
pip install -r requirements.txt
streamlit run PsychAssist_streamlit.py
```

## Tests

```bash
pip install -r requirements.txt pytest
python -m py_compile PsychAssist_streamlit.py psychassist_workflows.py
pytest -q
```

## Repository structure

- `PsychAssist_streamlit.py` — main Streamlit application
- `psychassist_workflows.py` — additional specialty clinical workflow screens and additive table setup
- `tests/` — automated tests
- `.streamlit/secrets.toml.example` — configuration template; never put real credentials here
- `SECURITY.md` — current security limitations and minimum safeguards
- `COMMERCIAL_READINESS.md` — product and commercial-readiness roadmap
- `USER_GUIDE.md` — user workflow guide
- `setup.md` — local and hosted setup instructions

## Intended users and data boundaries

- Intended users: healthcare professionals, clinical psychologists, epidemiologists, public-health teams and institutional administrators with authorised roles.
- No patient-facing portal, consumer counselling workflow or direct-to-consumer service is part of the product scope.
- Clinical workflows may contain identifiable records and require strict role/patient access controls before real-patient use.
- The epidemiology workspace accepts approved aggregate or appropriately de-identified datasets in memory; it does not automatically extract identifiable clinical records. Small-cell suppression is a display safeguard, not proof of anonymity.
- Incidence/prevalence claims require valid case definitions, observation periods and appropriate denominators.

## Current limitations

- No complete clinician-level or patient-level access isolation or role-based access-control system.
- Handwritten-note encryption does not encrypt all patient records, workflow tables, database files or exports.
- PostgreSQL/Supabase integration requires live integration testing and migration validation before production use.
- Local SQLite data can be lost if the host's filesystem is ephemeral or the app is redeployed.
- Clinical rules, medication references and screening-scale implementations require qualified review and rights/licensing checks.
- No independent security assessment, privacy impact assessment, regulatory review or clinical validation is claimed.

## Licence and third-party rights

No open-source licence is currently granted for this repository. All rights in original project materials are reserved by their respective owners, subject to third-party software, instrument, content and data rights. Contact the repository owner for commercial licensing discussions. This notice does not claim ownership of third-party materials.


## Personal psychiatry reference release

The personal-use branch adds a separate reference database for adult psychiatry. It currently contains 39 generic psychotropic medicine entries, 11 high-level treatment pathways and 11 guideline/policy references. Content is stored in a dedicated SQLite file (`psychassist_reference.sqlite3`) and seeded/versioned from repository data on app startup. It is separate from the patient/workflow database.

This is an initial curated index, not a complete or continuously updated formulary. Exact dosing and titration schedules are intentionally not copied from the older 2019 Bangladesh National Formulary into a 2026 reference without current verification. The database now includes the official BDNF 2019 and Bangladesh National Mental Health Strategic Plan 2020-2030 as local context, alongside WHO mhGAP 2023 and selected NICE guidance. Bangladesh registration/brand status, current DGDA-approved product information, prices/availability and local product-specific prescribing details still require direct verification. Paediatric, perinatal and geriatric treatment pathways are not covered in this initial release. Newer agents such as cariprazine, lumateperone, brexpiprazole, esketamine and zuranolone are included only as jurisdiction-specific reference entries; US FDA indications do not establish Bangladesh approval or availability. Verify live source documents before clinical use.

## Android package

The `android/` project is a native Android WebView shell for the hosted Streamlit application. GitHub Actions builds a debug APK and publishes it as a workflow artifact. The APK requires internet access and a hosted Streamlit deployment configured to use this branch; it is not a fully offline native rewrite. Do not put database credentials, API keys or signing secrets in source code. A release-signed APK requires a private signing key stored as GitHub Actions secrets.
