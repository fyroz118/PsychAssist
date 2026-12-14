"""Pure clinical scoring and report helpers used by PsychAssist.

These rules are prototype decision-support logic. They require clinical
validation and must not be used as autonomous diagnostic or triage rules.
"""

def has_s(sel, s): return s in sel

def severity_grader(score):
    if score <= 5: return "Mild"
    if score <= 12: return "Moderate"
    if score <= 20: return "Severe"
    return "Very Severe"

def depressive_logic(sel, dur, aff):
    if not (has_s(sel, "Low mood") or has_s(sel, "Anhedonia")): return 0
    s = 12
    for x in ["Fatigue", "Hopelessness", "Excessive guilt", "Suicidal thoughts", "Sleep disturbance", "Poor concentration"]:
        if has_s(sel, x): s += 2
    if sum(1 for x in ["Grandiosity", "Increased energy", "Reduced sleep"] if has_s(sel, x)) >= 2: s -= 8
    if dur in ["Weeks", "Months"]: s += 2
    if aff == "Depressed": s += 3
    return max(s, 0)

def mania_logic(sel, dur, sp, th):
    if not (has_s(sel, "Reduced sleep") and has_s(sel, "Increased energy")): return 0
    s = 12
    for x in ["Grandiosity", "Pressured speech", "Racing thoughts", "Risk-taking behavior", "Distractibility"]:
        if has_s(sel, x): s += 2
    if dur in ["Days", "Weeks"]: s += 2
    if sp == "Pressured": s += 3
    if th == "Flight of ideas": s += 3
    return max(s, 0)

def psychosis_logic(sel, dur, sp, th):
    if not (has_s(sel, "Auditory hallucinations") or has_s(sel, "Visual hallucinations") or has_s(sel, "Delusions")): return 0
    s = 12
    for x in ["Paranoia", "Disorganized speech", "Negative symptoms"]:
        if has_s(sel, x): s += 2
    if dur in ["Months", "Years"]: s += 3
    if sp == "Disorganized": s += 3
    if th == "Disorganized": s += 4
    return max(s, 0)

def delirium_logic(sel, dur, onset, fluc):
    if not (has_s(sel, "Confusion") and has_s(sel, "Disorientation")): return 0
    s = 15
    if has_s(sel, "Fluctuating attention") or has_s(sel, "Visual hallucinations"): s += 3
    if dur in ["Hours", "Days"]: s += 5
    if onset == "Sudden": s += 4
    if fluc: s += 4
    return max(s, 0)

def diagnose_mdd(sel, dur, imp):
    cnt = sum(1 for x in ["Low mood", "Anhedonia", "Fatigue", "Hopelessness", "Excessive guilt", "Suicidal thoughts", "Sleep disturbance", "Poor concentration"] if has_s(sel, x))
    core = has_s(sel, "Low mood") or has_s(sel, "Anhedonia")
    nom = not (has_s(sel, "Grandiosity") or has_s(sel, "Increased energy"))
    if cnt >= 5 and core and nom and dur in ["Weeks", "Months"] and imp != "None reported":
        return {"diagnosis": "Major Depressive Disorder", "status": "CRITERIA FULLY MET", "confidence": "HIGH"}
    if cnt >= 3:
        return {"diagnosis": "Major Depressive Disorder", "status": "PARTIAL CRITERIA", "confidence": "MODERATE"}
    return None

def diagnose_mania(sel, dur):
    cnt = sum(1 for x in ["Reduced sleep", "Increased energy", "Grandiosity", "Pressured speech", "Racing thoughts", "Risk-taking behavior", "Distractibility"] if has_s(sel, x))
    if cnt >= 4 and has_s(sel, "Reduced sleep") and has_s(sel, "Increased energy") and dur in ["Days", "Weeks"]:
        return {"diagnosis": "Bipolar I Disorder - Manic Episode", "status": "CRITERIA FULLY MET", "confidence": "HIGH"}
    return None

def diagnose_schizophrenia(sel, dur):
    core = has_s(sel, "Delusions") or has_s(sel, "Auditory hallucinations")
    cnt = sum(1 for x in ["Auditory hallucinations", "Visual hallucinations", "Delusions", "Paranoia", "Disorganized speech", "Negative symptoms"] if has_s(sel, x))
    if core and cnt >= 2 and dur in ["Months", "Years"]:
        return {"diagnosis": "Schizophrenia Spectrum Disorder", "status": "CRITERIA FULLY MET", "confidence": "HIGH"}
    return None

def diagnose_delirium(sel, dur, fluc):
    if has_s(sel, "Confusion") and has_s(sel, "Disorientation") and (has_s(sel, "Fluctuating attention") or fluc) and dur in ["Hours", "Days"]:
        return {"diagnosis": "Delirium", "status": "CRITERIA FULLY MET", "confidence": "HIGH"}
    return None

def organic_psychosis_detector(sel, onset, fluc, sz, focal, hi):
    sc = 0
    if has_s(sel, "Visual hallucinations"): sc += 3
    if has_s(sel, "Confusion"): sc += 4
    if fluc: sc += 4
    if sz: sc += 4
    if focal: sc += 5
    if onset == "Sudden": sc += 3
    if hi: sc += 4
    if sc >= 15: lvl = "VERY HIGH suspicion of organic psychosis"
    elif sc >= 10: lvl = "HIGH suspicion of organic psychosis"
    elif sc >= 6: lvl = "MODERATE suspicion of organic psychosis"
    else: lvl = "LOW suspicion of organic psychosis"
    return lvl, sc

def risk_assessment(sel, plan, cmd, vio, means):
    sc = 0
    if has_s(sel, "Suicidal thoughts"): sc += 3
    if plan: sc += 6
    if cmd: sc += 6
    if vio: sc += 5
    if means: sc += 4
    if sc >= 15: return "CRITICAL RISK", "IMMEDIATE HOSPITALIZATION REQUIRED", sc
    if sc >= 10: return "HIGH RISK", "URGENT psychiatric consultation required", sc
    if sc >= 5: return "MODERATE RISK", "Enhanced monitoring required", sc
    return "LOW RISK", "Routine monitoring", sc

def mixed_features_detector(sel):
    dep = sum(1 for x in ["Low mood", "Anhedonia", "Hopelessness", "Excessive guilt", "Suicidal thoughts"] if has_s(sel, x))
    man = sum(1 for x in ["Reduced sleep", "Increased energy", "Grandiosity", "Pressured speech", "Racing thoughts"] if has_s(sel, x))
    return dep >= 3 and man >= 3

def generate_mse(sp, aff, th, ins, jud):
    sm = {"Normal": "normal rate and rhythm", "Pressured": "rapid, difficult to interrupt", "Slow": "reduced rate", "Disorganized": "disorganized"}
    am = {"Normal": "full range", "Flat": "severely reduced", "Depressed": "sad, discouraged", "Labile": "rapidly changing"}
    tm = {"Normal": "logical and goal-directed", "Tangential": "off-topic", "Disorganized": "illogical", "Flight of ideas": "rapid shifts"}
    im = {"Good": "excellent awareness", "Partial": "partial recognition", "Poor": "limited awareness"}
    jm = {"Good": "intact", "Fair": "mildly impaired", "Poor": "moderately impaired", "Impaired": "markedly impaired"}
    return ("Speech: " + sm.get(sp, "normal") + ". Affect: " + am.get(aff, "normal") + ". Thought: " + tm.get(th, "normal") + ". Insight: " + im.get(ins, "good") + ". Judgment: " + jm.get(jud, "intact") + ".")

def generate_ai_insights(top, sev, risk, formal):
    L = ["### Clinical Overview", "Primary presentation: **" + top + "** (" + sev.lower() + " severity)."]
    if formal:
        names = [d["diagnosis"] for d in formal if d.get("status") == "CRITERIA FULLY MET"]
        if names:
            L += ["", "### Criteria", "Meets criteria for: **" + ", ".join(names) + "** (decision support only)."]
    L += ["", "### Risk"]
    if "HIGH" in risk or "CRITICAL" in risk:
        L.append("High/critical risk - do not leave unattended; remove means; emergency services; consider admission.")
    elif "MODERATE" in risk:
        L.append("Moderate risk - enhanced monitoring and safety planning.")
    else:
        L.append("Low risk - routine monitoring.")
    L += ["", "### Notes - " + top]
    edu = {
        "Depressive Syndrome": ["SSRIs + CBT first-line.", "Monitor suicide risk early in treatment.", "Rule out medical causes."],
        "Manic Syndrome": ["Lithium/valproate first-line.", "Avoid antidepressants in acute mania.", "Monitor levels/LFTs."],
        "Psychotic Syndrome": ["Antipsychotics first-line.", "Early intervention improves outcomes.", "Rule out substance/medical causes."],
        "Delirium Syndrome": ["Medical emergency - treat cause.", "Non-pharm measures first.", "Haloperidol only if severe agitation."],
    }
    for x in edu.get(top, ["Correlate with full clinical assessment."]):
        L.append("- " + x)
    L += ["", "### Follow-up", "Reassess 1-2 weeks; monitor adherence/side effects; recheck risk each visit."]
    return "\n".join(L)

def phq9_severity(s):
    return ("None-Minimal" if s <= 4 else "Mild" if s <= 9 else "Moderate" if s <= 14 else "Moderately Severe" if s <= 19 else "Severe")

def gad7_severity(s):
    return ("Minimal" if s <= 4 else "Mild" if s <= 9 else "Moderate" if s <= 14 else "Severe")
