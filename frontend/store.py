"""Supabase sign-in and saved queues. Every query runs as the signed-in user, so row-level security scopes it."""

import os
from datetime import datetime, timezone

import streamlit as st
from supabase import create_client


class StoreError(Exception):
    pass


def _setting(name):
    value = os.environ.get(name, "")
    if not value:
        try:
            value = st.secrets.get(name, "")
        except Exception:
            value = ""
    return value.strip()


SUPABASE_URL = _setting("SUPABASE_URL").rstrip("/")
SUPABASE_KEY = _setting("SUPABASE_PUBLISHABLE_KEY")


def configured():
    return bool(SUPABASE_URL and SUPABASE_KEY)


def _client():
    # One client per browser session: it holds that user's auth session in memory.
    if "supabase" not in st.session_state:
        st.session_state.supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    return st.session_state.supabase


def _call(fn):
    try:
        return fn()
    except Exception as err:
        raise StoreError(getattr(err, "message", None) or str(err) or type(err).__name__) from err


def sign_in(email, password):
    res = _call(lambda: _client().auth.sign_in_with_password({"email": email, "password": password}))
    return {"id": res.user.id, "email": res.user.email}


def sign_up(email, password):
    """Returns the user when signed in right away, or None when Supabase asks them to confirm their email first."""
    res = _call(lambda: _client().auth.sign_up({"email": email, "password": password}))
    if res.session is None:
        return None
    return {"id": res.user.id, "email": res.user.email}


def sign_out():
    try:
        _client().auth.sign_out()
    except Exception:
        pass
    st.session_state.pop("supabase", None)


def latest_run():
    """The user's most recent run with its saved statuses and drafts, or None."""
    runs = _call(
        lambda: _client().table("outreach_runs").select("id, profile, results")
        .order("created_at", desc=True).limit(1).execute()
    ).data
    if not runs:
        return None
    run = runs[0]
    items = _call(
        lambda: _client().table("outreach_items").select("handle, status, draft").eq("run_id", run["id"]).execute()
    ).data
    run["status"] = {i["handle"]: i["status"] for i in items if i["status"] != "queue"}
    run["drafts"] = {i["handle"]: i["draft"] for i in items if i["draft"]}
    return run


def create_run(user_id, profile, queue):
    row = {"user_id": user_id, "profile": profile, "results": queue}
    return _call(lambda: _client().table("outreach_runs").insert(row).execute()).data[0]["id"]


def save_item(user_id, run_id, handle, status, draft):
    row = {
        "run_id": run_id,
        "user_id": user_id,
        "handle": handle,
        "status": status,
        "draft": draft or "",
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _call(lambda: _client().table("outreach_items").upsert(row, on_conflict="run_id,handle").execute())
