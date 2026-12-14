# Connect PsychAssist to Supabase on Streamlit Community Cloud

PsychAssist uses PostgreSQL through `psycopg2`. Supabase is PostgreSQL, so the app can connect directly without the Supabase REST API or a Supabase service-role key.

## 1. Get the correct connection string

1. Open the Supabase project: `psuouhfvjtgigmzfoykp`.
2. Open **Connect** in the project dashboard.
3. Select **Session pooler**.
4. Copy the PostgreSQL connection string shown by Supabase.
5. Replace the password placeholder with the database password. If the password contains reserved URL characters (for example `@`, `:`, `/`, `#`, `?` or a space), URL-encode those characters before inserting it into the URI.

Use the exact host, username, and port supplied by Supabase. Session pooler normally uses port `5432` and a username containing the project reference. Do not construct the pooler hostname or username manually.

Do not use the Transaction pooler URI (normally port `6543`) for this app's current psycopg2 connection configuration. Do not use a Supabase `service_role` API key as a database password.

## 2. Configure Streamlit Community Cloud secrets

1. Open the PsychAssist app in the Streamlit Community Cloud dashboard.
2. Open the app menu and select **Settings** / **Secrets** (the label may vary).
3. Add the following TOML, replacing every placeholder with a strong unique value and the Session Pooler URI:

```toml
[app]
require_auth = true

[auth.users]
clinician_one = "REPLACE_WITH_A_LONG_UNIQUE_PASSWORD"

[database]
url = "PASTE_THE_SUPABASE_SESSION_POOLER_URI_HERE"

[encryption]
key = "REPLACE_WITH_A_FERNET_KEY"
```

Generate a Fernet key locally with:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Use a separate password for each authorised user. Never put real credentials in GitHub, source code, screenshots, issue reports, or chat messages. Do not commit `.streamlit/secrets.toml`.

## 3. Deploy and verify

After saving secrets, restart or redeploy the Streamlit app. PsychAssist should connect to Supabase and create its current tables if they do not already exist.

Verify with synthetic test records:
- Sign in with the configured account.
- Save a test assessment.
- Open Report / History and confirm the record is retrievable.
- Restart the app and confirm the test record remains.
- Delete the synthetic test record if the app's current interface supports it.

If the app reports a database connection error, verify the URI, database password, pooler host, username, port, and URL encoding. Do not switch to SQLite as a workaround: when a database URL is configured, PsychAssist intentionally stops if PostgreSQL is unavailable.

## 4. Important data and security limitations

- The current app connects using a PostgreSQL database credential on the server. Keep that credential only in Streamlit secrets.
- This connection does not automatically provide per-clinician Supabase Row Level Security. The app's current authentication is not a complete multi-tenant access-control system.
- The optional Fernet feature encrypts handwritten-note payloads only; it does not encrypt all patient fields, the database, exports, or backups.
- Existing SQLite records are not automatically migrated to Supabase.
- Test the schema, backup and restore process, permissions, and concurrent use before any real-patient deployment.
- Use synthetic or de-identified data until independent clinical, privacy, legal, and security review is complete. PsychAssist is a prototype, not a validated diagnostic tool or approved medical device.
