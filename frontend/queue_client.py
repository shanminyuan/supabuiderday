"""Loads sample data and talks to the backend. The contract is in ../API_CONTRACT.md."""
import json
import os
from pathlib import Path

import requests

DATA = Path(__file__).parent / "data"
# Without BACKEND_URL the app runs as a demo with simulated scores and makes no network call.
BACKEND_URL = os.environ.get("BACKEND_URL", "").rstrip("/")
TAGS = ("Talk now", "Nurture", "Skip")
TEXT_FIELDS = ("i_can_offer", "they_can_offer", "reason", "first_dm")


class BackendError(Exception):
    """The backend could not give us a usable queue."""


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def build_queue(payload, followers):
    """Check results against the contract, add name/bio/posts, sort by score."""
    results = payload.get("results") if isinstance(payload, dict) else payload
    if not isinstance(results, list):
        raise BackendError("the response has no results list")
    people = {f["handle"]: f for f in followers}
    queue = {}
    for r in results:
        if not isinstance(r, dict):
            continue
        handle, score = r.get("handle"), r.get("match_score")
        valid = (
            isinstance(handle, str)
            and handle in people
            and isinstance(score, (int, float))
            and not isinstance(score, bool)
            and 0 <= score <= 100
            and r.get("priority_tag") in TAGS
            and all(isinstance(r.get(k), str) for k in TEXT_FIELDS)
        )
        if valid:
            queue[handle] = {**people[handle], **r, "match_score": round(score)}
    if not queue:
        raise BackendError("no result matched the expected format")
    return sorted(queue.values(), key=lambda p: -p["match_score"])


def pick_provider():
    """LLM_PROVIDER wins. Otherwise use whichever key the backend has, preferring OpenAI."""
    if os.environ.get("LLM_PROVIDER"):
        return os.environ["LLM_PROVIDER"]
    try:
        config = requests.get(f"{BACKEND_URL}/api/config", timeout=3).json()
        if config.get("anthropicConfigured") and not config.get("openaiConfigured"):
            return "anthropic"
    except (requests.RequestException, ValueError, AttributeError):
        pass
    return "openai"


def fetch_queue(my_profile, followers):
    provider = pick_provider()
    try:
        res = requests.post(
            f"{BACKEND_URL}/api/analyze",
            json={"profile": my_profile, "followers": followers, "provider": provider},
            timeout=(3, 120),
        )
    except requests.Timeout:
        raise BackendError("the backend took too long to answer") from None
    except requests.RequestException:
        raise BackendError(f"could not reach the backend at {BACKEND_URL}") from None
    try:
        body = res.json()
    except ValueError:
        raise BackendError(f"the backend returned {res.status_code} without JSON") from None
    if res.status_code != 200:
        detail = body.get("error") if isinstance(body, dict) else None
        raise BackendError(f"the backend returned {res.status_code}: {detail or 'no reason given'}")
    return build_queue(body, followers)
