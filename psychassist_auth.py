"""Credential comparison helpers, isolated from Streamlit UI code."""
import hmac


def valid_login(username, password, user_names=None, app_password=None):
    """Validate individual accounts, or a shared password if no users exist."""
    user_names = user_names or {}
    try:
        has_individual_accounts = bool(user_names)
        expected = user_names.get(username) if username else None
    except Exception:
        has_individual_accounts = False
        expected = None
    if has_individual_accounts:
        if expected is None:
            return False
        expected = str(expected)
        return bool(expected) and hmac.compare_digest(str(password).encode("utf-8"), expected.encode("utf-8"))
    if app_password:
        return hmac.compare_digest(str(password).encode("utf-8"), str(app_password).encode("utf-8"))
    return False
