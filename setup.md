# PsychAssist Setup

## 1. Local development

```bash
pip install -r requirements.txt
streamlit run PsychAssist_streamlit.py
```

Local development defaults to SQLite and does not require sign-in. Use synthetic or de-identified data only.

## 2. Hosted deployment — authentication is required

Before sharing a hosted URL, configure Streamlit secrets using `.streamlit/secrets.toml.example` as a template.

Minimum configuration:

```toml
[app]
require_auth = true

[auth.users]
clinician_one = "REPLACE_WITH_A_LONG_UNIQUE_PASSWORD"
```

Do not commit real secrets. Prefer individual accounts over a shared password. The current app has no full role-based access-control system.

## 3. Encryption limitation

Generate a Fernet key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Place it under `[encryption] key`. This feature currently encrypts handwritten-note payloads only; it does not encrypt every patient field, the database file, or exported backups.

## 4. PostgreSQL

Set `[database] url` to a PostgreSQL connection string with TLS. If the configured database is unavailable, the app stops rather than silently switching to SQLite. PostgreSQL support still requires integration testing and migration validation before production use.

## 5. Deployment checklist

- Enable authentication and use unique credentials.
- Use a managed database with restricted access, TLS, backups, and restore testing.
- Keep patient data out of public demos, screenshots, logs, and GitHub issues.
- Review `SECURITY.md` and `COMMERCIAL_READINESS.md`.
- Obtain legal, privacy, security, and clinical review before any real-patient pilot.

## 6. Tests

```bash
pip install -r requirements.txt pytest
python -m py_compile PsychAssist_streamlit.py
pytest -q
```
