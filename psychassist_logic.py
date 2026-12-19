"""Prototype clinical decision-support helpers.

All outputs are prompts for clinician review, not diagnoses or autonomous triage.
The simplified symptom rules below are deliberately labelled as possible patterns.
They are not validated diagnostic algorithms.
"""

def has_s(sel, s):
    return s in (sel or [])

def severity_grader(score):
    if score <= 5: return "Mild"
    if score <= 12: return "Moderate"
    if score <= 20: return "Severe"
    return "Very Severe"

def depressive_logic(sel, dur, aff):
    if not (has_s(sel, "Low mood") or has_s(sel, "Anhedonia")): return 0
    score = 12
    for item in ["Fatigue", "Hopelessness", "Excessive guilt", "Suicidal thoughts", "Sleep disturbance", "Poor concentration"]:
        if has_s(sel, item): score += 2
    if sum(has_s(sel, item) for item in ["Grandiosity", "Increased energy", "Reduced sleep"]) >= 2:
        score -= 8
    if dur in ["Weeks", "Months"]: score += 2
    if aff == "Depressed": score += 3
    return max(score, 0)

def mania_logic(sel, dur, sp, th):
    if not (has_s(sel, "Reduced sleep") and has_s(sel, "Increased energy")): return 0
    score = 12
    for item in ["Grandiosity", "Pressured speech", "Racing thoughts", "Risk-taking behavior", "Distractibility"]:
        if has_s(sel, item): score += 2
    if dur in ["Days", "Weeks"]: score += 2
    if sp == "Pressured": score += 3
    if th == "Flight of ideas": score += 3
    return max(score, 0)

def psychosis_logic(sel, dur, sp, th):
    if not any(has_s(sel, item) for item in ["Auditory hallucinations", "Visual hallucinations", "Delusions"]): return 0
    score = 12
    for item in ["Paranoia", "Disorganized speech", "Negative symptoms"]:
        if has_s(sel, item): score += 2
    if dur in ["Months", "Years"]: score += 3
    if sp == "Disorganized": score += 3
    if th == "Disorganized": score += 4
    return max(score, 0)

def delirium_logic(sel, dur, onset, fluc):
    if not (has_s(sel, "Confusion") and has_s(sel, "Disorientation")): return 0
    score = 15
    if has_s(sel, "Fluctuating attention") or has_s(sel, "Visual hallucinations"): score += 3
    if dur in ["Hours", "Days"]: score += 5
    if onset == "Sudden": score += 4
    if fluc: score += 4
    return max(score, 0)

def _possible(diagnosis, reason):
    return {"diagnosis": diagnosis, "status": "POSSIBLE PATTERN — CLINICIAN REVIEW REQUIRED",
            "confidence": "NOT ESTABLISHED", "limitations": reason}

def diagnose_mdd(sel, dur, imp):
    symptoms = ["Low mood", "Anhedonia", "Fatigue", "Hopelessness", "Excessive guilt",
                "Suicidal thoughts", "Sleep disturbance", "Poor concentration"]
    count = sum(has_s(sel, item) for item in symptoms)
    core = has_s(sel, "Low mood") or has_s(sel, "Anhedonia")
    if count >= 3 and core:
        return _possible("Depressive symptom pattern",
            "This screen does not establish episode duration, full symptom criteria, impairment, exclusions, or differential diagnoses.")
    return None

def diagnose_mania(sel, dur):
    symptoms = ["Reduced sleep", "Increased energy", "Grandiosity", "Pressured speech",
                "Racing thoughts", "Risk-taking behavior", "Distractibility"]
    count = sum(has_s(sel, item) for item in symptoms)
    if count >= 3 and has_s(sel, "Reduced sleep") and has_s(sel, "Increased energy"):
        return _possible("Possible manic symptom pattern",
            "Exact episode duration, mood change, functional severity/hospitalisation, substance/medical causes, and differential diagnoses require assessment.")
    return None

def diagnose_schizophrenia(sel, dur):
    symptoms = ["Delusions", "Auditory hallucinations", "Visual hallucinations",
                "Paranoia", "Disorganized speech", "Negative symptoms"]
    count = sum(has_s(sel, item) for item in symptoms)
    if count >= 2 and any(has_s(sel, item) for item in ["Delusions", "Auditory hallucinations", "Disorganized speech"]):
        return _possible("Psychosis symptom pattern",
            "This screen cannot establish the required duration, functional decline, exclusion criteria, or distinguish primary from secondary psychosis.")
    return None

def diagnose_delirium(sel, dur, fluc):
    if has_s(sel, "Confusion") and has_s(sel, "Disorientation") and (has_s(sel, "Fluctuating attention") or fluc) and dur in ["Hours", "Days"]:
        return _possible("Possible acute confusional state",
            "Urgent medical assessment is required; establish acute change from baseline, inattention, cause, and differential diagnoses.")
    return None

def organic_psychosis_detector(sel, onset, fluc, sz, focal, hi):
    score = 0
    if has_s(sel, "Visual hallucinations"): score += 3
    if has_s(sel, "Confusion"): score += 4
    if fluc: score += 4
    if sz: score += 4
    if focal: score += 5
    if onset == "Sudden": score += 3
    if hi: score += 4
    if score >= 15: level = "VERY HIGH clinical concern — urgent medical assessment"
    elif score >= 10: level = "HIGH clinical concern — prompt medical assessment"
    elif score >= 6: level = "MODERATE clinical concern — assess medical causes"
    else: level = "No major flags captured — medical causes are not excluded"
    return level, score

def risk_assessment(sel, plan, cmd, vio, means):
    """Conservative flagging only; never labels a person 'low risk'."""
    score = 0
    ideation = has_s(sel, "Suicidal thoughts")
    if ideation: score += 3
    if plan: score += 6
    if cmd: score += 6
    if vio: score += 5
    if means: score += 4
    if plan or cmd or vio:
        return "URGENT SAFETY REVIEW", "Immediate in-person clinical assessment; maintain safety and follow local emergency protocol.", score
    if ideation or means:
        return "SAFETY REVIEW REQUIRED", "Complete a direct suicide assessment, collaborative safety plan, and timely clinician review. Do not infer risk from this score.", score
    return "NOT DETERMINED", "No positive indicator was selected. This is not evidence of low risk; complete and document a clinical assessment.", score

def mixed_features_detector(sel):
    dep = sum(has_s(sel, item) for item in ["Low mood", "Anhedonia", "Hopelessness", "Excessive guilt", "Suicidal thoughts"])
    man = sum(has_s(sel, item) for item in ["Reduced sleep", "Increased energy", "Grandiosity", "Pressured speech", "Racing thoughts"])
    return dep >= 3 and man >= 3

def generate_mse(sp, aff, th, ins, jud):
    speech = {"Normal": "normal rate and rhythm", "Pressured": "rapid, difficult to interrupt", "Slow": "reduced rate", "Disorganized": "disorganized"}
    affect = {"Normal": "full range", "Flat": "severely reduced", "Depressed": "sad, discouraged", "Labile": "rapidly changing"}
    thought = {"Normal": "logical and goal-directed", "Tangential": "off-topic", "Disorganized": "illogical", "Flight of ideas": "rapid shifts"}
    insight = {"Good": "excellent awareness", "Partial": "partial recognition", "Poor": "limited recognition"}
    judgment = {"Good": "intact", "Fair": "mildly impaired", "Poor": "moderately impaired", "Impaired": "markedly impaired"}
    return ("Speech: " + speech.get(sp, "not documented") + ". Affect: " + affect.get(aff, "not documented") +
            ". Thought: " + thought.get(th, "not documented") + ". Insight: " + insight.get(ins, "not documented") +
            ". Judgment: " + judgment.get(jud, "not documented") + ".")

def generate_ai_insights(top, sev, risk, formal):
    lines = ["### Clinical overview", "Presentation entered: **" + str(top) + "**; symptom score band: " + str(sev) + ".",
             "", "### Diagnostic decision support",
             "Any pattern shown is a prompt for clinician review, not a diagnosis or validated probability."]
    if formal:
        lines += ["", "Potential patterns requiring review:"]
        lines += ["- " + item.get("diagnosis", "Unspecified") + ": " + item.get("limitations", "Review full clinical criteria.")
                  for item in formal]
    lines += ["", "### Safety", str(risk),
              "Do not use an automated score to rule out suicide risk or determine admission/discharge.",
              "", "### Clinical note", "Correlate with history, examination, collateral information, medical/substance causes, and current guidelines.",
              "Treatment decisions and follow-up intervals require an individual clinician assessment."]
    return "\n".join(lines)

def phq9_severity(score):
    return ("None-Minimal" if score <= 4 else "Mild" if score <= 9 else "Moderate" if score <= 14 else "Moderately Severe" if score <= 19 else "Severe")

def gad7_severity(score):
    return ("Minimal" if score <= 4 else "Mild" if score <= 9 else "Moderate" if score <= 14 else "Severe")
