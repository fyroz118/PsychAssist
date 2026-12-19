# Security Policy

PsychAssist is an early-stage clinical software prototype. It is not approved or validated as a medical device and must not be used as the sole basis for diagnosis, triage, prescribing, or emergency decisions.

## Before any hosted or real-patient use

1. Set `[app] require_auth = true` in Streamlit secrets.
2. Configure individual credentials under `[auth.users]`; avoid shared clinic passwords where possible.
3. Use a managed database with TLS, restricted network access, backups, and access logging.
4. Use synthetic or de-identified data until an independent security and privacy review is complete.
5. Restrict database, backup, export, and deployment access to authorised personnel.
6. Establish a documented retention, deletion, incident-response, and backup-restoration process.
7. Obtain legal advice on applicable Bangladesh privacy, health-data, professional, and software requirements.

## Intended product and data boundaries

PsychAssist is intended for authorised healthcare and public-health professionals and institutions, not patients. Clinical records and epidemiological datasets must remain separated. The epidemiology prototype accepts approved aggregate or appropriately de-identified files in memory; it does not make identifiable patient data safe merely by suppressing small counts.

## Current limitations

- Authentication is optional for local development. A hosted deployment without authentication is unsafe for patient-identifiable data.
- The optional Fernet feature encrypts handwritten-note payloads only. It does not encrypt every database field, database file, Excel export, CSV export, or downloaded backup.
- The application has no complete role-based access-control system.
- Audit logging is an application feature, not a tamper-proof compliance audit system.
- No independent penetration test, threat model, clinical validation study, or regulatory assessment is claimed.
- Do not use real patient data in demonstrations, screenshots, issue reports, or public test deployments.

## Reporting a vulnerability

Do not publish patient data, credentials, database files, or exploit details in a public issue. Contact the repository owner privately through GitHub's security reporting facilities if enabled, or use a private communication channel.
