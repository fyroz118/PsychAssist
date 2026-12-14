import PsychAssist_streamlit as app

from PsychAssist_streamlit import (
    severity_grader, depressive_logic, mania_logic, psychosis_logic,
    delirium_logic, risk_assessment, phq9_severity, gad7_severity,
)

def test_severity_grader():
    assert severity_grader(0) == "Mild"
    assert severity_grader(8) == "Moderate"
    assert severity_grader(15) == "Severe"
    assert severity_grader(30) == "Very Severe"

def test_depressive_logic_core():
    s = ["Low mood", "Anhedonia", "Fatigue", "Hopelessness", "Suicidal thoughts"]
    assert depressive_logic(s, "Weeks", "Depressed") > 10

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

def test_risk_levels():
    lvl, rec, score = risk_assessment(
        ["Suicidal thoughts"], True, False, False, True)
    assert lvl in ("HIGH RISK", "CRITICAL RISK")

def test_scale_severities():
    assert phq9_severity(3) == "None-Minimal"
    assert phq9_severity(27) == "Severe"
    assert gad7_severity(4) == "Minimal"
    assert gad7_severity(20) == "Severe"


def test_login_accepts_configured_individual_account(monkeypatch):
    monkeypatch.setattr(app, "USER_NAMES", {"clinician_a": "long-test-password"})
    monkeypatch.setattr(app, "APP_PASSWORD", None)
    assert app._valid_login("clinician_a", "long-test-password")
    assert not app._valid_login("clinician_a", "wrong-password")
    assert not app._valid_login("unknown", "long-test-password")


def test_login_accepts_shared_password_only_when_configured(monkeypatch):
    monkeypatch.setattr(app, "USER_NAMES", {})
    monkeypatch.setattr(app, "APP_PASSWORD", "clinic-test-password")
    assert app._valid_login("", "clinic-test-password")
    assert not app._valid_login("", "incorrect")


def test_postgres_sql_adapter(monkeypatch):
    monkeypatch.setattr(app, "USE_PG", True)
    sql = "CREATE TABLE example (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT); SELECT * FROM example WHERE name=?"
    adapted = app._adapt(sql)
    assert "SERIAL PRIMARY KEY" in adapted
    assert "name=%s" in adapted
