from html import escape

import streamlit as st

from dm_box import dm_box
from orbit_intro import orbit_intro
from queue_client import BACKEND_URL, BackendError, build_queue, fetch_queue, load

st.set_page_config(page_title="Orbit", page_icon=":material/orbit:", layout="wide")

CSS = """
<style>
.block-container { max-width: 1180px; padding-top: 2.5rem; }
.brand { font-size: 34px; font-weight: 700; letter-spacing: -.035em; line-height: 1.1; }
.sub { color: #6E6E73; font-size: 16px; margin-top: 4px; }
.stButton button { border-radius: 999px; min-height: 44px; }
.stButton button[kind="primary"], .stButton button[kind="primary"] * { color: #FFF; font-weight: 650; }
.stButton button[kind="primary"]:is(:hover, :focus, :active) { background: #3A3A3C; border-color: #3A3A3C; }
.people { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }
.person { position: relative; aspect-ratio: 4 / 5; border-radius: 18px; overflow: hidden; line-height: 1.25; }
.person img { width: 100%; height: 100%; object-fit: cover; display: block; filter: grayscale(1); transition: filter .4s; }
.person:hover img { filter: none; }
.person::after { content: ""; position: absolute; inset: 0; border-radius: inherit;
  background: linear-gradient(transparent 45%, rgba(0,0,0,.72)); }
.person div { position: absolute; z-index: 1; color: #FFF; left: 12px; right: 6px; bottom: 11px; }
.person b, .person span { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.person b { font-size: 14.5px; letter-spacing: -.01em; }
.person span { font-size: 14px; color: rgba(255,255,255,.75); }
.head { display: flex; gap: 20px; align-items: flex-start; }
.head img { width: 104px; height: 130px; object-fit: cover; border-radius: 16px; flex: none; }
.who { flex: 1; min-width: 0; }
.name { font-size: 24px; font-weight: 700; letter-spacing: -.02em; line-height: 1.2; }
.handle { color: #6E6E73; font-weight: 400; font-size: 16px; letter-spacing: 0; overflow-wrap: anywhere; }
.role { font-weight: 600; font-size: 15px; margin-top: 4px; }
.bio { color: #424245; margin-top: 4px; line-height: 1.45; }
.rank { text-align: right; }
.score { font-size: 60px; font-weight: 700; line-height: .95; letter-spacing: -.045em; font-variant-numeric: tabular-nums; }
.tag { display: inline-block; white-space: nowrap; font-size: 14px; font-weight: 600; margin-top: 8px;
  padding: 3px 11px; border-radius: 999px; }
.talk-now { background: #1D1D1F; color: #FFF; }
.nurture { box-shadow: inset 0 0 0 1px #86868B; color: #1D1D1F; }
.skip { background: #E8E8ED; color: #424245; }
.swap { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 20px 0 18px; }
.swap > div { padding: 14px 16px; border-radius: 14px; background: #FFF; line-height: 1.45; }
.swap .give { background: #1D1D1F; color: #FFF; }
.swap b, .why b { display: block; font-size: 14px; margin-bottom: 3px; }
.why { margin-bottom: 4px; line-height: 1.5; }
.st-key-top_card { background: #F5F5F7; border-radius: 22px; padding: 22px; }
[data-testid="stExpander"] details { background: #FFF; }
@media (max-width: 640px) {
  .people { grid-template-columns: repeat(2, 1fr); }
  .swap { grid-template-columns: 1fr; }
  .head { flex-wrap: wrap; }
  .who { flex-basis: 55%; }
  .rank { text-align: left; }
}
</style>
"""
INTRO_CSS = """
<style>
.stApp { overflow: hidden; }
[data-testid="stHeader"] { display: none; }
.block-container { max-width: none; padding: 0; }
</style>
"""
VIEWS = {"queue": "To contact", "later": "Later", "sent": "Sent", "skipped": "Skipped"}

state = st.session_state
state.setdefault("queue", None)
state.setdefault("status", {})
state.setdefault("drafts", {})
state.setdefault("notice", None)
state.setdefault("run", 0)
state.setdefault("started", False)

followers = load("mock_profiles")
sample_profile = load("my_profile")


def start():
    state.started = True


def generate(profile):
    notice = None
    if not BACKEND_URL:
        queue = build_queue(load("cached_results"), followers)
    else:
        try:
            queue = fetch_queue(profile, followers)
            missing = len(followers) - len(queue)
            if missing:
                notice = f"{missing} of {len(followers)} followers came back without a usable result."
        except BackendError as err:
            queue = build_queue(load("cached_results"), followers)
            notice = f"Live scoring failed: {str(err).rstrip('.')}. Showing simulated scores for the sample profile."
    state.queue, state.notice = queue, notice
    state.status, state.drafts = {}, {}
    state.view = "queue"
    state.run += 1


def on_action(handle, key):
    action = state[key].action
    if not action:
        return
    state.drafts[handle] = action["draft"]
    state.status[handle] = action["type"]
    if action["type"] == "sent":
        st.toast(f"DM copied. Paste it to {handle} on X.", icon=":material/content_copy:")


def image_url(person):
    """Scene pictures live in static/, named after the handle. Replace a file to change a picture."""
    return f"app/static/{person['handle'].lstrip('@')}.jpg"


def restore(handle):
    state.status.pop(handle, None)


def person_html(p):
    e = {k: escape(v) for k, v in p.items() if isinstance(v, str)}
    tag_class = p["priority_tag"].lower().replace(" ", "-")
    return f"""
    <div class="head">
      <img src="{escape(image_url(p))}" alt="">
      <div class="who">
        <div class="name">{e["name"]} <span class="handle">{e["handle"]}</span></div>
        <div class="role">{e.get("role", "")} · {e.get("location", "")}</div>
        <div class="bio">{e["bio"] or "No bio"}</div>
      </div>
      <div class="rank">
        <div class="score" title="Match score out of 100">{p["match_score"]}</div>
        <span class="tag {tag_class}">{e["priority_tag"]}</span>
      </div>
    </div>
    <div class="swap">
      <div class="give"><b>You can offer</b>{e["i_can_offer"]}</div>
      <div class="get"><b>They can offer</b>{e["they_can_offer"]}</div>
    </div>
    <div class="why"><b>Why this match</b>{e["reason"]}</div>
    """


def person_body(p, view):
    handle = p["handle"]
    st.html(person_html(p))
    with st.popover("Last 3 posts", type="tertiary"):
        for post in p["posts"]:
            st.text(post)
    if view in ("queue", "later"):
        key = f"dm_{state.run}_{view}_{handle}"
        dm_box(
            key=key,
            data={"dm": state.drafts.get(handle, p["first_dm"])},
            on_action_change=lambda: on_action(handle, key),
        )
    else:
        if state.drafts.get(handle):
            st.text(state.drafts[handle])
        st.button("Move back to queue", key=f"back_{handle}", on_click=restore, args=(handle,))


if not state.started:
    st.html(INTRO_CSS)
    people = [{"name": f["name"], "location": f.get("location", ""), "image": image_url(f)} for f in followers]
    orbit_intro(key="intro", data={"people": people}, on_start_change=start)
    st.stop()

st.html(CSS)
left, right = st.columns([1, 2.1], gap="large")

with left:
    st.html('<div class="brand">Orbit</div><div class="sub">Find the followers worth talking to</div>')
    identity = st.text_area("Who I am", sample_profile["identity"], height=110)
    goals = st.text_area("What I want", sample_profile["goals"], height=110)
    offers = st.text_area("What I can offer", sample_profile["offers"], height=110)
    clicked = st.button(f"Rank {len(followers)} followers", type="primary", width="stretch")
    if not BACKEND_URL:
        st.caption("Demo: fictional accounts, simulated scores")

with right:
    if clicked:
        profile = {"identity": identity.strip(), "goals": goals.strip(), "offers": offers.strip()}
        if all(profile.values()):
            with st.spinner(f"Reading {len(followers)} bios and their recent posts"):
                generate(profile)
        else:
            st.error("Fill in all three profile fields first.")

    if state.queue is None:
        st.subheader(f"{len(followers)} followers, not ranked yet")
        st.write("Check your profile, then rank them to see who to message first and why.")
        cards = "".join(
            f'<div class="person"><img src="{escape(image_url(f))}" alt="">'
            f'<div><b>{escape(f["name"])}</b><span>{escape(f.get("location", ""))}</span></div></div>'
            for f in followers
        )
        st.html(f'<div class="people">{cards}</div>')
    else:
        groups = {v: [p for p in state.queue if state.status.get(p["handle"], "queue") == v] for v in VIEWS}
        if state.notice:
            st.warning(state.notice)
        view = st.segmented_control(
            "View",
            list(VIEWS),
            key="view",
            required=True,
            format_func=lambda v: f"{VIEWS[v]} ({len(groups[v])})",
            label_visibility="collapsed",
        )
        people = groups[view]
        if not people:
            st.info("You're all caught up." if view == "queue" else "Nobody here yet.")
        for i, p in enumerate(people):
            if i == 0:
                with st.container(border=True, key="top_card"):
                    person_body(p, view)
            else:
                label = f"**{p['match_score']}** \u2003{p['name']} \u2003:gray[{p['priority_tag']} · {p.get('role', '')}]"
                with st.expander(label, key=f"row_{state.run}_{view}_{p['handle']}"):
                    person_body(p, view)
