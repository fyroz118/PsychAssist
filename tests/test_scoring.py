import pytest

from psychassist_logic import (
    severity_grader, depressive_logic, mania_logic, psychosis_logic,
    delirium_logic, risk_assessment, diagnose_mdd, diagnose_mania,
    diagnose_schizophrenia, diagnose_delirium, phq9_severity, gad7_severity,
)
from psychassist_auth import valid_login
from psychassist_db import adapt_sql


def test_severity_grader():
    assert severity_grader(0) == "Mild"
    assert severity_grader(8) == "Moderate"
    assert severity_grader(15) == "Severe"
    assert severity_grader(30) == "Very Severe"


def test_depressive_logic_core():
    symptoms = ["Low mood", "Anhedonia", "Fatigue", "Hopelessness", "Suicidal thoughts"]
    assert depressive_logic(symptoms, "Weeks", "Depressed") > 10


def test_mania_requires_core():
    assert mania_logic(["Grandiosity"], "Days", "Normal", "Normal") == 0
    assert mania_logic(["Reduced sleep", "Increased energy", "Grandiosity"],
                       "Days", "Pressured", "Flight of ideas") > 12


def test_psychosis_requires_core():
    assert psychosis_logic(["Paranoia"], "Months", "Normal", "Normal") == 0
    assert psychosis_logic(["Delusions", "Auditory hallucinations"], "Months",
                           "Normal", "Normal") > 10


def test_delirium_requires_confusion_and_disorientation():
    assert delirium_logic(["Confusion"], "Days", "Sudden", True) == 0
    assert delirium_logic(["Confusion", "Disorientation", "Fluctuating attention"],
                          "Days", "Sudden", True) > 15


def test_suicide_risk_never_auto_labels_low():
    level, recommendation, score = risk_assessment([], False, False, False, False)
    assert level == "NOT DETERMINED"
    assert "not evidence of low risk" in recommendation
    assert score == 0


def test_suicidal_ideation_requires_review():
    level, recommendation, score = risk_assessment(["Suicidal thoughts"], False, False, False, False)
    assert level == "SAFETY REVIEW REQUIRED"
    assert "direct suicide assessment" in recommendation
    assert score > 0


def test_plan_or_command_triggers_urgent_review():
    level, recommendation, score = risk_assessment([], True, False, False, False)
    assert level == "URGENT SAFETY REVIEW"
    assert "Immediate in-person clinical assessment" in recommendation


def test_screening_patterns_are_not_confirmed_diagnoses():
    mdd = diagnose_mdd(["Low mood", "Anhedonia", "Fatigue", "Hopelessness"], "Weeks", "Impaired")
    mania = diagnose_mania(["Reduced sleep", "Increased energy", "Grandiosity", "Pressured speech"], "Weeks")
    psychosis = diagnose_schizophrenia(["Delusions", "Auditory hallucinations"], "Years")
    delirium = diagnose_delirium(["Confusion", "Disorientation", "Fluctuating attention"], "Days", True)
    for result in (mdd, mania, psychosis, delirium):
        assert result is not None
        assert result["status"].startswith("POSSIBLE PATTERN")
        assert result["confidence"] == "NOT ESTABLISHED"


def test_scale_severities():
    assert phq9_severity(3) == "None-Minimal"
    assert phq9_severity(27) == "Severe"
    assert gad7_severity(4) == "Minimal"
    assert gad7_severity(20) == "Severe"


def test_login_accepts_configured_individual_account():
    users = {"clinician_a": "long-test-password"}
    assert valid_login("clinician_a", "long-test-password", users)
    assert not valid_login("clinician_a", "wrong-password", users)
    assert not valid_login("unknown", "long-test-password", users)


def test_login_accepts_shared_password_only_when_no_users_exist():
    assert valid_login("", "clinic-test-password", {}, "clinic-test-password")
    assert not valid_login("unknown", "clinic-test-password",
                           {"clinician_a": "individual-password"},
                           "clinic-test-password")
    assert not valid_login("", "incorrect", {}, "clinic-test-password")


def test_postgres_sql_adapter():
    sql = ("CREATE TABLE example (id INTEGER PRIMARY KEY AUTOINCREMENT, "
           "name TEXT); SELECT * FROM example WHERE name=?")
    adapted = adapt_sql(sql, use_postgres=True)
    assert "SERIAL PRIMARY KEY" in adapted
    assert "name=%s" in adapted
    assert adapt_sql(sql, use_postgres=False) == sql


def test_login_supports_unicode_passwords():
    assert valid_login("clinician", "পাসওয়ার্ড-পরীক্ষা",
                       {"clinician": "পাসওয়ার্ড-পরীক্ষা"})
