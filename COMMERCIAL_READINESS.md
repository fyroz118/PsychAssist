# PsychAssist — Commercial Readiness and Product Strategy

## Product status

PsychAssist is an early-stage professional-only B2B prototype intended for doctors, psychiatrists, clinical psychologists, epidemiologists, public-health professionals and mental-health institutions. The long-term vision has two distinct pillars: (1) a clinical information/workflow system and (2) a mental-health epidemiology and surveillance workspace. It is not intended for patients or direct-to-consumer counselling.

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

### Epidemiology and population-health analysis
- Import institution-approved aggregate or appropriately de-identified CSV/XLSX datasets in memory.
- Require a documented data dictionary and core fields for period, geography, age group, sex, case definition and case count.
- Review missingness, invalid values, duplicate grouping keys and denominator issues before analysis.
- Produce stratified descriptive summaries and time trends.
- Calculate crude rates per 100,000 only when a valid positive denominator is supplied; do not label these incidence/prevalence without an appropriate design and case definition.
- Apply configurable small-cell display suppression and provide a warning that suppression alone does not guarantee anonymity.
- Keep epidemiology inputs separate from identifiable clinical records; no automatic patient-level extraction is implemented.

### Therapy and service operations
- Psychotherapy modality, session goals, interventions, progress, between-session tasks and next-session planning.
- Appointment types/status, clinician role, referral destination/urgency/status and team action tracking.
- Aggregate service analytics for assessment volume, syndrome patterns, appointment workload, referrals and therapy modalities.

These are workflow templates inspired by common mental-health service needs; they are not representations of proprietary LifeSpring, MindSheba or other provider systems.

## Product sequencing and market strategy

### Phase 1 — Validate institutional need
- Interview psychiatrists, clinical psychologists, epidemiologists and institutional administrators.
- Identify high-friction workflows and confirm whether institutions will participate in a pilot.
- Keep the first release narrow; do not build every feature before user validation.

### Phase 2 — Clinical prototype
- Prioritise psychiatric history, MSE, reviewed screening instruments, medication monitoring, follow-up and referral workflows.
- Complete clinical review, role-based access, patient-level isolation, auditability and security work before real-patient deployment.

### Phase 3 — Epidemiology workspace
- Expand aggregate data intake, data dictionaries, case definitions, data quality, stratified analysis, denominator validation, surveillance review and reporting.
- Keep approved epidemiological datasets logically and operationally separate from identifiable clinical records.

### Phase 4 — Institutional pilot and commercialisation
- Run a time-limited pilot with one willing institution using synthetic or formally approved data.
- Measure workflow time, completeness, usability and reporting utility.
- Establish licensing, implementation, training, support and maintenance terms only after willingness to pay is tested.

### Target partnership roles
- ITmedicus: potential first technology/product-development partner; no partnership or endorsement is implied until agreed in writing.
- LifeSpring, MindSheba and other mental-health providers: potential clinical workflow reviewers or pilot institutions; their internal software capabilities must be confirmed directly, not inferred from public websites.
- Hospitals and public-health/research organisations: potential institutional users for clinical or epidemiological modules.

### Commercial models to evaluate
- Institutional subscription or per-clinician/team licensing.
- Enterprise deployment and annual maintenance/support.
- Paid implementation, configuration and training.
- Research/surveillance module licensing for eligible organisations.
- Development partnership with explicit IP, licensing, exclusivity, revenue-share, data-processing and exit terms.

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
