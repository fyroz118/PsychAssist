import sqlite3


from psychassist_workflows import ensure_workflow_tables


def _connect(path):
    return sqlite3.connect(path)


def test_workflow_tables_are_created_additively(tmp_path):
    path = tmp_path / "workflow-test.sqlite"
    connection = _connect(path)
    connection.execute("CREATE TABLE existing_table (id INTEGER PRIMARY KEY, value TEXT)")
    connection.commit()
    connection.close()

    ensure_workflow_tables(lambda: _connect(path))

    connection = _connect(path)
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


def test_workflow_schema_can_be_initialized_twice(tmp_path):
    path = tmp_path / "workflow-repeat.sqlite"
    ensure_workflow_tables(lambda: _connect(path))
    ensure_workflow_tables(lambda: _connect(path))
    connection = _connect(path)
    count = connection.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type='table'"
    ).fetchone()[0]
    assert count >= 8
    connection.close()
