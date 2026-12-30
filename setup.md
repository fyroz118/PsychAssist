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


## 7. Android APK build and installation

The Android project is a native WebView wrapper around the hosted Streamlit service. Before installing, configure the Streamlit Community Cloud deployment to use the `personal-psychiatry-reference` branch and the `PsychAssist_streamlit.py` entry point, then verify the app in a mobile browser.

GitHub Actions builds a debug APK:
1. Open the repository's **Actions** tab.
2. Select **Build Android APK**.
3. Open the latest successful run on `personal-psychiatry-reference`.
4. Under **Artifacts**, download `psychassist-debug-apk`.
5. Extract the ZIP and install `app-debug.apk) on the Android device. Android may ask you to permit installation from that file manager/browser.

This APK requires an internet connection and a working hosted Streamlit deployment. It does not contain a local copy of the Streamlit server or a fully offline clinical reference database. The SQLite reference database is created on the server-side app filesystem at runtime; persistence depends on the hosting environment. Do not use this deployment for identifiable patient records.

The debug APK is for personal testing, not Play Store distribution. A release APK requires a private signing key and a separate signed-release workflow; keep signing keys and passwords in GitHub Actions secrets, never in the repository.
