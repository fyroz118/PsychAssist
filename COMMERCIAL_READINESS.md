# PsychAssist — Commercial Readiness Plan

## Product status

PsychAssist is an early-stage mental-health clinical workflow prototype. It supports structured psychiatric assessment, screening-scale scoring, clinical documentation, treatment tracking, follow-up, psychotherapy session summaries, referral and appointment workflows, team handover records and aggregate service summaries.

It is not a production-ready clinical information system, validated diagnostic instrument, or approved medical device. Outputs require review by qualified clinicians and must not replace clinical judgement.

## Product workflow scope

### Clinical documentation
- Patient registration and structured psychiatric history: presenting complaint, HPI, past psychiatric and medical history, family/developmental history, personal/social history, premorbid functioning, substance use and collateral source.
- Structured MSE: appearance, behavior, psychomotor activity, speech, mood, affect, thought form/content, perception, cognition, insight and judgment.
- Assessment reports, differential prompts and screening-scale records with longitudinal trends.

### Safety and continuity of care
- Clinician-authored risk formulation and collaborative safety-plan documentation.
- Warning signs, coping strategies, social supports, professional contacts, means-safety actions and emergency escalation steps.
- Medication response, adherence, adverse effects and physical/metabolic monitoring records.
- Follow-up, appointments, referral tracking and multidisciplinary handovers.

### Therapy and service operations
- Psychotherapy modality, session goals, interventions, progress, between-session tasks and next-session planning.
- Appointment types/status, clinician role, referral destination/urgency/status and team action tracking.
- Aggregate service analytics for assessment volume, syndrome patterns, appointment workload, referrals and therapy modalities.

These are workflow templates inspired by common mental-health service needs; they are not representations of proprietary LifeSpring, MindSheba or other provider systems.

## Current technical baseline

- Python and Streamlit application.
- Existing SQLite default and optional PostgreSQL/Supabase connection retained.
- New workflow tables are additive and created in the currently configured database.
- Optional sign-in using credentials held in Streamlit secrets.
- Optional Fernet encryption for handwritten-note payloads only.
- CSV and Excel exports and local database backup/restore.
- Automated tests for existing clinical logic and new workflow schema initialization.

## Explicit limitations — not production-ready

- Authentication does not provide clinician-level or patient-level data isolation.
- No full role-based permissions, secure account lifecycle or clinician-specific record filtering.
- New workflow records are not encrypted at application level; database/backup/export encryption is not comprehensive.
- The existing PostgreSQL/Supabase connection has not been integration-tested against the buyer's live project as part of this change.
- New tables are created additively, but no production migration/versioning framework has been implemented.
- Clinical rules, safety templates, screening instruments, medication-monitoring prompts and referral pathways have not undergone independent clinical validation or rights/licensing review.
- No penetration test, privacy impact assessment, regulatory assessment or production-readiness certification is claimed.

Use synthetic/de-identified data only until these gaps are addressed.

## Required before a paid clinical pilot

### Product and clinical
- Define intended users, use cases, exclusions and clinic-specific workflows.
- Have every clinical field, template, emergency message, screening scale and generated report reviewed by qualified psychiatrists and relevant allied clinicians.
- Verify permissions/licensing for each screening scale, questionnaire, diagnostic classification and item wording.
- Add versioning and references for clinical rules and instrument versions.
- Conduct usability testing with representative psychiatrists, psychologists, counsellors and administrative staff using synthetic data.
- Validate the safety-plan workflow against local emergency and safeguarding pathways.

### Security and privacy
- Implement individual clinician accounts, role-based permissions and patient-level access isolation.
- Protect all patient data in transit and at rest, including workflow tables, database backups and exports.
- Review access controls, session handling, secrets management, audit integrity, deletion, retention and incident response.
- Complete a threat model and independent security assessment.
- Obtain Bangladesh-specific legal advice before processing identifiable health information.
- Define consent, confidentiality, psychotherapy-note handling and data-sharing policies.

### Engineering and operations
- Verify PostgreSQL/Supabase compatibility and migrations against a dedicated test database.
- Add automated end-to-end tests for each workflow, database operations, exports, backup/restore, authentication and permissions.
- Add structured error reporting, monitoring, backup verification and recovery procedures.
- Pin and scan dependencies; establish release/versioning practices.
- Separate development, staging and production environments.

## Commercial models to evaluate

1. Technical-development partnership.
2. Non-exclusive or exclusive licence.
3. Pilot deployment with a clinic or mental-health service.
4. Full acquisition after technical, legal and clinical due diligence.

No valuation or regulatory-compliance claim should be made until scope, ownership, third-party licences, validation evidence and operating costs have been reviewed.

## Recommended next milestone

Demonstrate the expanded workflows using synthetic data, obtain clinical and technical review, complete an access-control/security plan, and test with a small group of clinicians before any real-patient pilot.
