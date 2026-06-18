#!/usr/bin/env python3
"""
run_hue_query.py
-----------------
Authenticates to Hue (LDAP) and runs the CTAS query that builds
analytics_db.ab_test_causal_impact_daily on the Presto cluster.

Usage:
    python run_hue_query.py
"""

import getpass
import json
import pathlib
import sys
import time
import urllib3

import requests

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
HUE_BASE   = "https://hue.prod.platform.lan"
SQL_FILE   = pathlib.Path(__file__).parent / "query.sql"
INTERFACE  = "presto"          # change to "hive" if needed
VERIFY_SSL = False             # internal cert; skip verification

# Hue notebook/execute API endpoints
API_CREATE_SESSION = f"{HUE_BASE}/api/notebook/create_session/"
API_EXECUTE        = f"{HUE_BASE}/api/notebook/execute/"
API_CHECK_STATUS   = f"{HUE_BASE}/api/notebook/check_status/"
API_FETCH_RESULT   = f"{HUE_BASE}/api/notebook/fetch_result_data/"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _csrf_and_session(session: requests.Session) -> str:
    """Hit the login page to get a fresh CSRF token."""
    r = session.get(f"{HUE_BASE}/hue/accounts/login", verify=VERIFY_SSL)
    r.raise_for_status()
    # csrftoken is set as a cookie by the login page
    return session.cookies["csrftoken"]


def login(session: requests.Session, username: str, password: str) -> None:
    csrf = _csrf_and_session(session)
    payload = {
        "username":            username,
        "password":            password,
        "csrfmiddlewaretoken": csrf,
        "next":                "/",
    }
    headers = {
        "Referer":       f"{HUE_BASE}/hue/accounts/login",
        "X-CSRFToken":   csrf,
    }
    r = session.post(
        f"{HUE_BASE}/hue/accounts/login",
        data=payload,
        headers=headers,
        verify=VERIFY_SSL,
        allow_redirects=True,
    )
    r.raise_for_status()
    # Hue returns 200 on the post even on failure; check we were redirected
    # away from the login page.
    if "accounts/login" in r.url:
        raise RuntimeError(
            "Login failed — check your credentials or "
            "try logging in via the browser first."
        )
    print(f"[✓] Logged in as {username}")


def create_session(session: requests.Session) -> dict:
    csrf = session.cookies.get("csrftoken", "")
    payload = {
        "notebook": json.dumps({"type": INTERFACE, "snippets": []}),
        "session":  json.dumps({"type": INTERFACE}),
    }
    headers = {"X-CSRFToken": csrf, "Referer": HUE_BASE}
    r = session.post(
        API_CREATE_SESSION,
        data=payload,
        headers=headers,
        verify=VERIFY_SSL,
    )
    r.raise_for_status()
    resp = r.json()
    if resp.get("status") != 0:
        raise RuntimeError(f"create_session failed: {resp}")
    print("[✓] Presto session created")
    return resp["session"]


def execute_query(
    session: requests.Session,
    hue_session: dict,
    sql: str,
) -> dict:
    csrf   = session.cookies.get("csrftoken", "")
    snippet = {
        "type":      INTERFACE,
        "statement": sql,
        "status":    "running",
        "database":  "analytics_db",
        "variables": [],
        "properties": {
            "files":      [],
            "functions":  [],
            "settings":   [],
        },
    }
    notebook = {
        "type":     INTERFACE,
        "snippets": [snippet],
    }
    payload = {
        "notebook":  json.dumps(notebook),
        "snippet":   json.dumps(snippet),
    }
    headers = {"X-CSRFToken": csrf, "Referer": HUE_BASE}
    r = session.post(
        API_EXECUTE,
        data=payload,
        headers=headers,
        verify=VERIFY_SSL,
    )
    r.raise_for_status()
    resp = r.json()
    if resp.get("status") != 0:
        raise RuntimeError(f"execute failed: {resp}")
    print(f"[✓] Query submitted — handle: {resp.get('handle', {}).get('secret', '?')}")
    return resp


def poll_until_done(
    session: requests.Session,
    notebook: dict,
    snippet_meta: dict,
    max_wait: int = 7200,  # 2 h
) -> dict:
    csrf    = session.cookies.get("csrftoken", "")
    headers = {"X-CSRFToken": csrf, "Referer": HUE_BASE}
    elapsed = 0
    interval = 5

    while elapsed < max_wait:
        payload = {
            "notebook": json.dumps(notebook),
            "snippet":  json.dumps(snippet_meta),
        }
        r = session.post(
            API_CHECK_STATUS,
            data=payload,
            headers=headers,
            verify=VERIFY_SSL,
        )
        r.raise_for_status()
        resp = r.json()
        status = resp.get("query_status", {}).get("status", "unknown")
        print(f"  [{elapsed:>5}s] status = {status}", end="\r", flush=True)

        if status in ("available", "success"):
            print(f"\n[✓] Query finished in {elapsed}s")
            return resp
        if status in ("failed", "expired", "canceled"):
            raise RuntimeError(f"Query ended with status '{status}': {resp}")

        time.sleep(interval)
        elapsed += interval
        # back-off a bit after first minute
        if elapsed > 60:
            interval = 15

    raise TimeoutError(f"Query still running after {max_wait}s")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    sql = SQL_FILE.read_text(encoding="utf-8")
    print(f"[i] Loaded SQL from {SQL_FILE}")
    print(f"[i] First 120 chars: {sql[:120].strip()!r}\n")

    username = input("Platform LDAP username (e.g. analytics_user): ").strip()
    password = getpass.getpass("LDAP password: ")

    with requests.Session() as s:
        login(s, username, password)
        hue_session = create_session(s)

        exec_resp   = execute_query(s, hue_session, sql)

        # Rebuild the snippet dict with the handle returned by execute
        snippet_with_handle = {
            "type":      INTERFACE,
            "statement": sql,
            "status":    "running",
            "database":  "analytics_db",
            "result":    exec_resp.get("handle", {}),
            "properties": {"files": [], "functions": [], "settings": []},
        }
        notebook_with_handle = {
            "type":     INTERFACE,
            "snippets": [snippet_with_handle],
        }

        try:
            poll_until_done(s, notebook_with_handle, snippet_with_handle)
        except (RuntimeError, TimeoutError) as exc:
            print(f"\n[✗] {exc}", file=sys.stderr)
            sys.exit(1)

    print("\n[✓] Done — table analytics_db.ab_test_causal_impact_daily is ready.")
    print("    Verify in Hue: SELECT COUNT(*) FROM analytics_db.ab_test_causal_impact_daily;")


if __name__ == "__main__":
    main()
