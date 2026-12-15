"""Additional psychiatric service workflows for PsychAssist.

These screens are prototype documentation aids. They do not provide
role-based access control, validated clinical instruments, or autonomous triage.
"""
from datetime import datetime


def ensure_workflow_tables(db):
    """Create additive workflow tables; never alter existing tables or DB settings."""
    statements = [
        """CREATE TABLE IF NOT EXISTS psychiatric_histories (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            presenting_complaint TEXT, history_present_illness TEXT,
            past_psychiatric_history TEXT, medical_surgical_history TEXT,
            family_history TEXT, developmental_history TEXT,
            personal_social_history TEXT, premorbid_personality TEXT,
            substance_history TEXT, collateral_source TEXT, consent_status TEXT,
            created_by TEXT, created_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS mse_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            appearance TEXT, behavior TEXT, rapport TEXT, psychomotor TEXT,
            speech TEXT, mood TEXT, affect TEXT, thought_form TEXT,
            thought_content TEXT, perception TEXT, orientation TEXT,
            attention_memory TEXT, insight TEXT, judgment TEXT,
            reliability TEXT, clinical_notes TEXT, created_by TEXT, created_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS safety_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            warning_signs TEXT, internal_coping TEXT, social_supports TEXT,
            professional_contacts TEXT, means_safety TEXT, emergency_steps TEXT,
            risk_review TEXT, review_date TEXT, created_by TEXT, created_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS medication_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            medication_name TEXT, perceived_benefit TEXT, adherence TEXT,
            adverse_effects TEXT, weight_bp TEXT, metabolic_monitoring TEXT,
            other_monitoring TEXT, clinician_plan TEXT, review_date TEXT,
            created_by TEXT, created_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS psychotherapy_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            modality TEXT, session_date TEXT, session_number TEXT,
            goals TEXT, interventions TEXT, response_progress TEXT,
            between_session_task TEXT, next_session TEXT, therapist TEXT,
            created_by TEXT, created_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            clinician TEXT, clinician_role TEXT, appointment_date TEXT,
            appointment_time TEXT, appointment_type TEXT, status TEXT,
            notes TEXT, created_by TEXT, created_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS referrals (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            referred_to TEXT, specialty TEXT, urgency TEXT, reason TEXT,
            referral_date TEXT, status TEXT, outcome TEXT,
            created_by TEXT, created_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS team_handovers (
            id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT,
            sender TEXT, recipient TEXT, recipient_role TEXT, handover_summary TEXT,
            action_required TEXT, due_date TEXT, status TEXT,
            created_by TEXT, created_at TEXT)""",
    ]
    c = db()
    try:
        for sql in statements:
            c.execute(sql)
        c.commit()
    finally:
        c.close()


def _patient_field(st, key):
    return st.text_input(
        "Patient", value=st.session_state.get("patient_name", ""),
        key=key
    ).strip()


def _save_notice(st, c, table, detail):
    c.commit()
    c.close()
    st.success("Saved to the configured database.")
    st.caption("Record type: " + table + " · " + str(detail))


def _history_page(st, db, date, datetime):
    st.title("Psychiatric History")
    st.caption("Structured clinical history. Record only information relevant to care and document consent/collateral sources.")
    with st.form("psychassist_psych_history"):
        patient = _patient_field(st, "ph_patient")
        complaint = st.text_area("Presenting complaints and duration")
        hpi = st.text_area("History of present illness", height=150)
        c1, c2 = st.columns(2)
        with c1:
            past = st.text_area("Past psychiatric history", height=110)
            medical = st.text_area("Medical and surgical history", height=110)
            family = st.text_area("Family history", height=110)
            developmental = st.text_area("Developmental / childhood history", height=110)
        with c2:
            personal = st.text_area("Personal, educational, occupational and social history", height=110)
            premorbid = st.text_area("Premorbid personality and baseline functioning", height=110)
            substance = st.text_area("Substance use history (substance, quantity, frequency, last use, consequences)", height=110)
            collateral = st.text_input("Collateral source and relationship")
            consent = st.selectbox("Consent / information source", ["Patient consent documented", "Collateral consent documented", "Consent not obtained", "Not applicable / clarify in notes"])
        submitted = st.form_submit_button("Save psychiatric history", type="primary")
    if submitted:
        if not patient:
            st.error("Select or enter a patient.")
        else:
            c = db()
            c.execute("""INSERT INTO psychiatric_histories
                (patient_name,presenting_complaint,history_present_illness,past_psychiatric_history,
                medical_surgical_history,family_history,developmental_history,personal_social_history,
                premorbid_personality,substance_history,collateral_source,consent_status,created_by,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (patient, complaint, hpi, past, medical, family, developmental, personal,
                 premorbid, substance, collateral, consent, st.session_state.get("user","?"), str(datetime.now())))
            _save_notice(st, c, "psychiatric_histories", patient)
    _show_recent(st, db, "psychiatric_histories",
                 ["id","patient_name","presenting_complaint","created_at"],
                 "Recent psychiatric histories")


def _mse_page(st, db, datetime):
    st.title("Structured Mental Status Examination")
    st.caption("Document observed findings, patient-reported experiences and uncertainty separately.")
    with st.form("psychassist_mse"):
        patient = _patient_field(st, "mse_patient")
        c1, c2 = st.columns(2)
        with c1:
            appearance = st.text_area("Appearance (dress, grooming, self-care)")
            behavior = st.text_area("Behavior, psychomotor activity and eye contact")
            rapport = st.selectbox("Rapport", ["Easily established", "Difficult to establish", "Guarded", "Hostile", "Fluctuating", "Not assessed"])
            speech = st.text_area("Speech (rate, volume, quantity, rhythm, spontaneity)")
            mood = st.text_input("Subjective mood (patient's words)")
            affect = st.text_area("Affect (range, reactivity, stability, congruence)")
            thought_form = st.text_area("Thought form / stream")
        with c2:
            thought_content = st.text_area("Thought content (preoccupations, obsessions, delusions, self-harm/violence thoughts)")
            perception = st.text_area("Perception (hallucinations, illusions, dissociation)")
            orientation = st.text_area("Orientation and consciousness")
            attention_memory = st.text_area("Attention, concentration and memory")
            insight = st.selectbox("Insight", ["Good", "Partial", "Poor", "Absent", "Not assessed"])
            judgment = st.selectbox("Judgment", ["Intact", "Impaired", "Variable", "Not assessed"])
            reliability = st.selectbox("Reliability of history", ["Good", "Fair", "Limited", "Unable to assess"])
        notes = st.text_area("Additional objective findings / limitations")
        submitted = st.form_submit_button("Save MSE", type="primary")
    if submitted:
        if not patient:
            st.error("Select or enter a patient.")
        else:
            c = db()
            c.execute("""INSERT INTO mse_records
                (patient_name,appearance,behavior,rapport,psychomotor,speech,mood,affect,thought_form,
                thought_content,perception,orientation,attention_memory,insight,judgment,reliability,
                clinical_notes,created_by,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (patient,appearance,behavior,rapport,"",speech,mood,affect,thought_form,thought_content,
                 perception,orientation,attention_memory,insight,judgment,reliability,notes,
                 st.session_state.get("user","?"),str(datetime.now())))
            _save_notice(st, c, "mse_records", patient)
    _show_recent(st, db, "mse_records",
                 ["id","patient_name","mood","affect","thought_form","created_at"],
                 "Recent MSE records")


def _safety_page(st, db, date, datetime):
    st.title("Safety Planning")
    st.warning("This is a documentation aid, not an automated risk assessment or emergency response system. Imminent danger requires immediate in-person assessment and local emergency procedures.")
    with st.form("psychassist_safety_plan"):
        patient = _patient_field(st, "safety_patient")
        risk_review = st.text_area("Clinician's current risk formulation (ideation, intent, plan, access, history, protective factors, uncertainty)")
        warning = st.text_area("Patient-specific warning signs / triggers")
        coping = st.text_area("Internal coping strategies the patient agrees to try")
        supports = st.text_area("Trusted people and safe places (with consent)")
        contacts = st.text_area("Treating team, crisis services and emergency contacts")
        means = st.text_area("Collaborative steps to reduce access to lethal means")
        emergency = st.text_area("Agreed escalation / emergency steps, including who will do what")
        review_date = st.date_input("Plan review date", value=date.today())
        confirmed = st.checkbox("I have reviewed this plan with the patient / documented why this was not possible.")
        submitted = st.form_submit_button("Save safety plan", type="primary")
    if submitted:
        if not patient:
            st.error("Select or enter a patient.")
        elif not confirmed:
            st.error("Confirm that the plan was reviewed or document the reason it was not possible.")
        else:
            c = db()
            c.execute("""INSERT INTO safety_plans
                (patient_name,warning_signs,internal_coping,social_supports,professional_contacts,
                means_safety,emergency_steps,risk_review,review_date,created_by,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (patient,warning,coping,supports,contacts,means,emergency,risk_review,str(review_date),
                 st.session_state.get("user","?"),str(datetime.now())))
            _save_notice(st, c, "safety_plans", patient)
    _show_recent(st, db, "safety_plans",
                 ["id","patient_name","risk_review","review_date","created_at"],
                 "Recent safety plans")


def _medication_page(st, db, date, datetime):
    st.title("Medication Response & Monitoring")
    st.caption("Complements the existing Treatment Tracker. Record clinician-reviewed response and monitoring; do not use this screen to generate prescriptions.")
    with st.form("psychassist_med_review"):
        patient = _patient_field(st, "medrev_patient")
        medication = st.text_input("Medication and formulation")
        benefit = st.selectbox("Perceived clinical response", ["Not yet assessed", "No benefit", "Partial benefit", "Meaningful benefit", "Worsening", "Unclear"])
        adherence = st.selectbox("Adherence", ["Not assessed", "Good", "Intermittent", "Poor", "Stopped", "Unknown"])
        adverse = st.text_area("Adverse effects / tolerability")
        weight_bp = st.text_input("Weight / BMI / blood pressure (include date and units)")
        metabolic = st.text_area("Metabolic monitoring (e.g. glucose or HbA1c, lipids; include date and units)")
        other = st.text_area("Other relevant monitoring (e.g. ECG/QTc, renal/thyroid, CBC, prolactin, EPS/AIMS where indicated)")
        plan = st.text_area("Clinician review and plan (including rationale for any change)")
        review_date = st.date_input("Review date", value=date.today())
        submitted = st.form_submit_button("Save medication review", type="primary")
    if submitted:
        if not patient or not medication.strip():
            st.error("Patient and medication are required.")
        else:
            c = db()
            c.execute("""INSERT INTO medication_reviews
                (patient_name,medication_name,perceived_benefit,adherence,adverse_effects,weight_bp,
                metabolic_monitoring,other_monitoring,clinician_plan,review_date,created_by,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (patient,medication,benefit,adherence,adverse,weight_bp,metabolic,other,plan,str(review_date),
                 st.session_state.get("user","?"),str(datetime.now())))
            _save_notice(st, c, "medication_reviews", patient)
    _show_recent(st, db, "medication_reviews",
                 ["id","patient_name","medication_name","perceived_benefit","adherence","review_date"],
                 "Recent medication reviews")


def _psychotherapy_page(st, db, date, datetime):
    st.title("Psychotherapy Session Record")
    st.caption("Use for a concise clinical session summary. Do not store highly sensitive private process notes in this prototype.")
    with st.form("psychassist_therapy"):
        patient = _patient_field(st, "therapy_patient")
        c1, c2 = st.columns(2)
        with c1:
            modality = st.selectbox("Modality", ["CBT", "DBT-informed", "Supportive", "Interpersonal", "Family", "Psychoeducation", "Motivational interviewing", "Trauma-focused (qualified provider)", "Other"])
            session_date = st.date_input("Session date", value=date.today())
            session_no = st.text_input("Session number")
            therapist = st.text_input("Therapist / clinician")
            goals = st.text_area("Treatment goals")
        with c2:
            interventions = st.text_area("Interventions / skills practised")
            response = st.text_area("Patient response, progress and barriers")
            homework = st.text_area("Between-session task / agreed practice")
            next_session = st.date_input("Next session", value=date.today())
        submitted = st.form_submit_button("Save psychotherapy session", type="primary")
    if submitted:
        if not patient:
            st.error("Select or enter a patient.")
        else:
            c = db()
            c.execute("""INSERT INTO psychotherapy_sessions
                (patient_name,modality,session_date,session_number,goals,interventions,response_progress,
                between_session_task,next_session,therapist,created_by,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (patient,modality,str(session_date),session_no,goals,interventions,response,homework,
                 str(next_session),therapist,st.session_state.get("user","?"),str(datetime.now())))
            _save_notice(st, c, "psychotherapy_sessions", patient)
    _show_recent(st, db, "psychotherapy_sessions",
                 ["id","patient_name","modality","session_date","therapist","next_session"],
                 "Recent psychotherapy sessions")


def _appointments_page(st, db, date, datetime):
    st.title("Appointments & Care Coordination")
    tab1, tab2, tab3 = st.tabs(["Appointments", "Referrals", "Team handover"])
    with tab1:
        with st.form("psychassist_appointment"):
            patient = _patient_field(st, "appt_patient")
            clinician = st.text_input("Clinician")
            role = st.selectbox("Clinician role", ["Psychiatrist", "Psychologist", "Counsellor", "Nurse", "Social worker", "Other"])
            appt_date = st.date_input("Appointment date", value=date.today())
            appt_time = st.time_input("Appointment time")
            kind = st.selectbox("Appointment type", ["Initial assessment", "Follow-up", "Psychotherapy", "Medication review", "Family meeting", "Crisis review", "Other"])
            status = st.selectbox("Status", ["Scheduled", "Confirmed", "Completed", "Cancelled", "Did not attend"])
            notes = st.text_area("Administrative / care coordination notes")
            submitted = st.form_submit_button("Save appointment")
        if submitted:
            if not patient:
                st.error("Select or enter a patient.")
            else:
                c = db()
                c.execute("""INSERT INTO appointments
                    (patient_name,clinician,clinician_role,appointment_date,appointment_time,
                    appointment_type,status,notes,created_by,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (patient,clinician,role,str(appt_date),str(appt_time),kind,status,notes,
                     st.session_state.get("user","?"),str(datetime.now())))
                _save_notice(st,c,"appointments",patient)
        _show_recent(st,db,"appointments",
                     ["id","patient_name","clinician","appointment_date","appointment_time","appointment_type","status"],
                     "Recent appointments")
    with tab2:
        with st.form("psychassist_referral"):
            patient = _patient_field(st, "ref_patient")
            destination = st.text_input("Referred service / clinician")
            specialty = st.selectbox("Specialty", ["Psychiatry", "Psychology", "Neurology", "Medicine", "Addiction services", "Social work", "Emergency department", "Other"])
            urgency = st.selectbox("Urgency (clinician-assigned)", ["Routine", "Soon", "Urgent", "Emergency — arrange immediate escalation"])
            reason = st.text_area("Reason and clinical question")
            ref_date = st.date_input("Referral date", value=date.today())
            status = st.selectbox("Referral status", ["Draft", "Sent", "Accepted", "Awaiting response", "Completed", "Declined"])
            outcome = st.text_area("Outcome / feedback")
            submitted = st.form_submit_button("Save referral")
        if submitted:
            if not patient or not destination.strip() or not reason.strip():
                st.error("Patient, destination and reason are required.")
            else:
                c = db()
                c.execute("""INSERT INTO referrals
                    (patient_name,referred_to,specialty,urgency,reason,referral_date,status,outcome,created_by,created_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (patient,destination,specialty,urgency,reason,str(ref_date),status,outcome,
                     st.session_state.get("user","?"),str(datetime.now())))
                _save_notice(st,c,"referrals",patient)
        _show_recent(st,db,"referrals",
                     ["id","patient_name","referred_to","specialty","urgency","referral_date","status"],
                     "Recent referrals")
    with tab3:
        st.warning("Team handover records are visible to anyone with application/database access until proper role-based access controls are implemented.")
        with st.form("psychassist_handover"):
            patient = _patient_field(st, "handover_patient")
            sender = st.text_input("Sender")
            recipient = st.text_input("Recipient")
            recipient_role = st.selectbox("Recipient role", ["Psychiatrist", "Psychologist", "Counsellor", "Nurse", "Social worker", "Other"])
            summary = st.text_area("Concise handover summary")
            action = st.text_area("Action required / responsible person")
            due = st.date_input("Due date", value=date.today())
            status = st.selectbox("Status", ["Open", "In progress", "Completed"])
            submitted = st.form_submit_button("Save handover")
        if submitted:
            if not patient or not recipient.strip() or not action.strip():
                st.error("Patient, recipient and required action are required.")
            else:
                c = db()
                c.execute("""INSERT INTO team_handovers
                    (patient_name,sender,recipient,recipient_role,handover_summary,action_required,due_date,status,created_by,created_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (patient,sender,recipient,recipient_role,summary,action,str(due),status,
                     st.session_state.get("user","?"),str(datetime.now())))
                _save_notice(st,c,"team_handovers",patient)
        _show_recent(st,db,"team_handovers",
                     ["id","patient_name","sender","recipient","action_required","due_date","status"],
                     "Recent handovers")


def _analytics_page(st, db, pd):
    st.title("Service Analytics")
    st.caption("Aggregate service-planning summaries only. Do not use for research or population surveillance without ethics approval, consent/data governance, de-identification review and appropriate small-cell suppression.")
    c = db()
    try:
        assessments = pd.read_sql_query("SELECT syndrome, severity, timestamp FROM assessments WHERE deleted_at IS NULL", c._raw)
        appts = pd.read_sql_query("SELECT appointment_type,status,appointment_date FROM appointments", c._raw)
        referrals = pd.read_sql_query("SELECT specialty,urgency,status FROM referrals", c._raw)
        therapy = pd.read_sql_query("SELECT modality,session_date FROM psychotherapy_sessions", c._raw)
    finally:
        c.close()
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Assessment records", len(assessments))
    k2.metric("Appointments", len(appts))
    k3.metric("Referrals", len(referrals))
    k4.metric("Therapy sessions", len(therapy))
    if not assessments.empty:
        st.subheader("Assessment patterns")
        st.bar_chart(assessments["syndrome"].fillna("Not recorded").value_counts())
        st.bar_chart(assessments["severity"].fillna("Not recorded").value_counts())
        assessments["month"] = pd.to_datetime(assessments["timestamp"], errors="coerce").dt.to_period("M").astype(str)
        monthly = assessments.groupby("month").size()
        st.subheader("Assessment volume by month")
        st.line_chart(monthly)
    if not appts.empty:
        st.subheader("Appointment status")
        st.bar_chart(appts["status"].fillna("Not recorded").value_counts())
        st.subheader("Appointment type")
        st.bar_chart(appts["appointment_type"].fillna("Not recorded").value_counts())
    if not referrals.empty:
        st.subheader("Referral workload")
        st.bar_chart(referrals["specialty"].fillna("Not recorded").value_counts())
        st.bar_chart(referrals["status"].fillna("Not recorded").value_counts())
    if not therapy.empty:
        st.subheader("Psychotherapy modalities")
        st.bar_chart(therapy["modality"].fillna("Not recorded").value_counts())


def _show_recent(st, db, table, columns, heading):
    st.divider()
    st.subheader(heading)
    c = db()
    try:
        selected = ", ".join(columns)
        df = __import__("pandas").read_sql_query(
            "SELECT " + selected + " FROM " + table + " ORDER BY id DESC LIMIT 25", c._raw
        )
    finally:
        c.close()
    if df.empty:
        st.info("No records yet.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def render_workflow_page(page, db, st, pd, date, datetime):
    """Render one of the added workflow pages."""
    if page == "Psychiatric History":
        _history_page(st, db, date, datetime)
    elif page == "Mental Status Examination":
        _mse_page(st, db, datetime)
    elif page == "Safety Planning":
        _safety_page(st, db, date, datetime)
    elif page == "Medication Review":
        _medication_page(st, db, date, datetime)
    elif page == "Psychotherapy Sessions":
        _psychotherapy_page(st, db, date, datetime)
    elif page == "Appointments & Referrals":
        _appointments_page(st, db, date, datetime)
    elif page == "Service Analytics":
        _analytics_page(st, db, pd)
