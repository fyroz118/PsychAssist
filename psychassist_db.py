"""Small SQL dialect helper shared by the app and its unit tests."""


def adapt_sql(sql, use_postgres=False):
    """Translate the limited SQLite SQL patterns used by this app to PostgreSQL."""
    if not use_postgres:
        return sql
    sql = sql.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
    return sql.replace("?", "%s")
