import sqlite3

from psychassist_workflows import ensure_workflow_tables


def test_workflow_tables_are_created_additively():
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE existing_table (id INTEGER PRIMARY KEY, value TEXT)")
    ensure_workflow_tables(lambda: connection)
    tables = {
        row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    expected = {
        "existing_table", "psychiatric_histories", "mse_records", "safety_plans",
        "medication_reviews", "psychotherapy_sessions", "appointments",
        "referrals", "team_handovers",
    }
    assert expected.issubset(tables)
    connection.close()


def test_workflow_schema_can_be_initialized_twice():
    connection = sqlite3.connect(":memory:")
    ensure_workflow_tables(lambda: connection)
    ensure_workflow_tables(lambda: connection)
    connection.close()
