from html import escape
from urllib.parse import quote

import streamlit as st

import store
from dm_box import dm_box
from landing import CSS as STORY_CSS, story_html
from orbit_intro import orbit_intro
from queue_client import BACKEND_URL, BackendError, build_queue, fetch_queue, load

st.set_page_config(page_title="Orbit", page_icon=":material/orbit:", layout="wide")

CSS = """
<style>
.stApp { background: radial-gradient(60% 55% at 18% 8%, rgba(184,205,232,.55), transparent 70%), radial-gradient(45% 40% at 88% 4%, rgba(214,224,240,.5), transparent 70%), #FAFAFB; }
.block-container { max-width: 1180px; padding-top: 2.5rem; }
.brand { font-family: Newsreader, Georgia, serif; font-size: 40px; font-weight: 400; letter-spacing: -.025em; line-height: 1.1; }
.sub { color: #6B7280; font-size: 16px; margin-top: 4px; }
.stButton button { border-radius: 999px; min-height: 44px; }
.stButton button[kind="primary"], .stButton button[kind="primary"] * { color: #FFF; font-weight: 650; }
.stButton button[kind="primary"]:is(:hover, :focus, :active) { background: #2E323B; border-color: #2E323B; }
.people { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }
.person { position: relative; aspect-ratio: 4 / 5; border-radius: 18px; overflow: hidden; line-height: 1.25;
  box-shadow: 0 10px 24px rgba(30,40,60,.12), 0 0 0 1px rgba(20,30,50,.06); }
.person img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform .4s; }
.person:hover img { transform: scale(1.04); }
.person::after { content: ""; position: absolute; inset: 0; border-radius: inherit;
  background: linear-gradient(transparent 45%, rgba(0,0,0,.72)); }
.person div { position: absolute; z-index: 1; color: #FFF; left: 12px; right: 6px; bottom: 11px; }
.person b, .person span { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.person b { font-size: 14.5px; letter-spacing: -.01em; }
.person span { font-size: 14px; color: rgba(255,255,255,.75); }
.head { display: flex; gap: 20px; align-items: flex-start; }
.head img { width: 104px; height: 130px; object-fit: cover; border-radius: 16px; flex: none; }
.who { flex: 1; min-width: 0; }
.name { font-family: Newsreader, Georgia, serif; font-size: 28px; font-weight: 400; letter-spacing: -.02em; line-height: 1.2; }
.handle { color: #6B7280; font-weight: 400; font-size: 16px; letter-spacing: 0; overflow-wrap: anywhere; }
.role { font-weight: 600; font-size: 15px; margin-top: 4px; }
.bio { color: #4B5563; margin-top: 4px; line-height: 1.45; }
.rank { text-align: right; }
.score { font-family: Newsreader, Georgia, serif; font-size: 68px; font-weight: 400; line-height: .9; letter-spacing: -.035em; font-variant-numeric: tabular-nums; }
.tag { display: inline-block; white-space: nowrap; font-size: 14px; font-weight: 600; margin-top: 8px;
  padding: 3px 11px; border-radius: 999px; }
.talk-now { background: #16181D; color: #FFF; }
a.tag { text-decoration: none; cursor: pointer; transition: transform .15s, box-shadow .15s; }
a.tag:hover { transform: translateY(-1px); box-shadow: 0 6px 14px rgba(30,40,60,.18); }
a.tag:focus-visible { outline: 2px solid #5B8DEF; outline-offset: 2px; }
a.talk-now, a.talk-now:hover { color: #FFF; }
a.nurture, a.nurture:hover { color: #374151; }
a.skip, a.skip:hover { color: #6B7280; }
.nurture { background: #FFF; box-shadow: inset 0 0 0 1px #D1D5DB; color: #374151; }
.skip { background: #EEF0F3; color: #6B7280; }
.swap { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 20px 0 18px; }
.swap > div { padding: 14px 16px; border-radius: 14px; background: #FFF; line-height: 1.45;
  box-shadow: 0 0 0 1px #E8EBF0; }
.swap .give { background: #EAF1FC; box-shadow: 0 0 0 1px #D3E1F7; }
.swap b, .why b { display: block; font-size: 14px; margin-bottom: 3px; }
.why { margin-bottom: 4px; line-height: 1.5; }
.st-key-top_card { background: #FFF; border-radius: 22px; padding: 22px;
  box-shadow: 0 18px 44px rgba(30,40,60,.10), 0 0 0 1px rgba(20,30,50,.06); }
[data-testid="stExpander"] details { background: #FFF; box-shadow: 0 2px 8px rgba(30,40,60,.04); }
@media (max-width: 640px) {
  .people { grid-template-columns: repeat(2, 1fr); }
  .swap { grid-template-columns: 1fr; }
  .head { flex-wrap: wrap; }
  .who { flex-basis: 55%; }
  .rank { text-align: left; }
}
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
state.setdefault("user", None)
state.setdefault("run_id", None)
state.setdefault("profile", None)

followers = load("mock_profiles")
sample_profile = load("my_profile")


def start():
    state.started = True
    state.to_top = True


# Entering the product from the bottom of the story page would otherwise keep the old scroll position.
scroll_top = st.components.v2.component(
    "orbit_scroll_top",
    html="<span></span>",
    js="""export default function ({ parentElement }) {
  for (let el = parentElement; el; el = el.parentElement || el.getRootNode().host) if (el.scrollTop) el.scrollTop = 0;
  window.scrollTo(0, 0);
}""",
)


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
    try:
        state.run_id = store.create_run(state.user["id"], profile, queue)
    except store.StoreError as err:
        state.run_id = None
        notice = " ".join(filter(None, [notice, f"Could not save this queue to Supabase: {err}"]))
    state.queue, state.notice, state.profile = queue, notice, profile
    state.status, state.drafts = {}, {}
    state.view = "queue"
    state.run += 1


def save(handle):
    if not state.run_id:
        return
    try:
        store.save_item(state.user["id"], state.run_id, handle, state.status.get(handle, "queue"), state.drafts.get(handle, ""))
    except store.StoreError as err:
        st.toast(f"Not saved: {err}", icon=":material/cloud_off:")


def resume():
    """Load the signed-in user's latest saved queue, if they have one."""
    try:
        run = store.latest_run()
    except store.StoreError as err:
        state.notice = f"Could not load your saved queue: {err}"
        return
    if run:
        state.queue, state.run_id, state.profile = run["results"], run["id"], run["profile"]
        state.status, state.drafts = run["status"], run["drafts"]
        state.view = "queue"
        state.run += 1


def sign_out():
    store.sign_out()
    for key in ("user", "queue", "run_id", "profile", "notice"):
        state[key] = None
    state.status, state.drafts = {}, {}


def on_action(handle, key):
    action = state[key].action
    if not action:
        return
    state.drafts[handle] = action["draft"]
    state.status[handle] = action["type"]
    save(handle)
    if action["type"] == "sent":
        st.toast(f"DM copied. Paste it to {handle} on X.", icon=":material/content_copy:")


def image_url(person):
    """Scene pictures live in static/, named after the handle. Replace a file to change a picture."""
    return f"app/static/{person['handle'].lstrip('@')}.jpg"


def restore(handle):
    state.status.pop(handle, None)
    save(handle)


def contact_link(p, draft):
    """Where the tag button goes: the X profile when we have one, otherwise an email draft holding the DM.
    Demo data uses example.com addresses, which never reach anyone."""
    if p.get("x_url", "").startswith("https://"):
        return p["x_url"], f"Open {p['name']} on X", True
    if p.get("email"):
        query = f"subject={quote('Quick hello')}&body={quote(draft)}"
        return f"mailto:{p['email']}?{query}", f"Email {p['name']} with this DM", False
    return None, "", False


def person_html(p, draft):
    e = {k: escape(v) for k, v in p.items() if isinstance(v, str)}
    tag_class = p["priority_tag"].lower().replace(" ", "-")
    href, hint, new_tab = contact_link(p, draft)
    if href:
        target = ' target="_blank" rel="noopener"' if new_tab else ""
        tag = (f'<a class="tag {tag_class}" href="{escape(href)}"{target} title="{escape(hint)}">'
               f'{e["priority_tag"]} <span aria-hidden="true">\u2197</span></a>')
    else:
        tag = f'<span class="tag {tag_class}">{e["priority_tag"]}</span>'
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
        {tag}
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
    st.html(person_html(p, state.drafts.get(handle, p["first_dm"])))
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


def auth_screen():
    st.html(CSS)
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        st.html('<div class="brand">Orbit</div><div class="sub">Sign in to save your queue and pick up where you left off</div>')
        if not store.configured():
            st.error("Sign-in is not configured. Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY, then restart the app.")
            return
        mode = st.segmented_control(
            "Account", ["Sign in", "Create account"], default="Sign in", key="auth_mode",
            required=True, label_visibility="collapsed",
        )
        with st.form("auth"):
            email = st.text_input("Email", autocomplete="email")
            password = st.text_input(
                "Password", type="password",
                autocomplete="current-password" if mode == "Sign in" else "new-password",
            )
            submitted = st.form_submit_button(mode, type="primary", width="stretch")
        if not submitted:
            return
        if not email.strip() or not password:
            st.error("Enter your email and password.")
            return
        try:
            if mode == "Sign in":
                user = store.sign_in(email.strip(), password)
            else:
                user = store.sign_up(email.strip(), password)
                if user is None:
                    st.success("Check your inbox to confirm your email, then sign in.")
                    return
        except store.StoreError as err:
            st.error(str(err))
            return
        state.user = user
        resume()
        st.rerun()


if not state.user:
    auth_screen()
    st.stop()


if not state.started:
    st.html(STORY_CSS)
    people = [{"name": f["name"], "location": f.get("location", ""), "image": image_url(f)} for f in followers]
    orbit_intro(key="intro", data={"people": people}, on_start_change=start)
    st.html(story_html(build_queue(load("cached_results"), followers)))
    st.button(f"Rank my {len(followers)} followers", key="cta", type="primary", on_click=start)
    st.html('<div class="lp-foot">Fictional accounts and simulated scores. Sign in to save your queue.</div>')
    st.stop()


if state.pop("to_top", False):
    scroll_top(key=f"top_{state.run}")

st.html(CSS)
left, right = st.columns([1, 2.1], gap="large")

with left:
    st.html('<div class="brand">Orbit</div><div class="sub">Find the followers worth talking to</div>')
    defaults = state.profile or sample_profile
    identity = st.text_area("Who I am", defaults["identity"], height=122)
    goals = st.text_area("What I want", defaults["goals"], height=122)
    offers = st.text_area("What I can offer", defaults["offers"], height=122)
    clicked = st.button(f"Rank {len(followers)} followers", type="primary", width="stretch")
    if not BACKEND_URL:
        st.caption("Demo: fictional accounts, simulated scores")
    st.caption(f"Signed in as {state.user['email']}. Your queue and drafts are saved.")
    st.button("Sign out", type="tertiary", on_click=sign_out)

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
