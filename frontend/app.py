from html import escape

import streamlit as st

from dm_box import dm_box
from queue_client import BackendError, build_queue, fetch_queue, load

st.set_page_config(page_title="Orbit", page_icon=":material/orbit:", layout="wide")

CSS = """
<style>
.block-container { max-width: 1180px; padding-top: 2.5rem; }
.brand { font-size: 30px; font-weight: 700; letter-spacing: -.02em; line-height: 1.1; }
.sub { color: #5A6776; font-size: 16px; margin-top: 4px; }
.head { display: flex; gap: 18px; align-items: flex-start; }
.score { font-size: 44px; font-weight: 700; line-height: 1; letter-spacing: -.03em;
  font-variant-numeric: tabular-nums; min-width: 58px; }
.who { flex: 1; min-width: 0; }
.name { font-size: 21px; font-weight: 700; line-height: 1.25; }
.handle { color: #5A6776; font-weight: 400; font-size: 16px; overflow-wrap: anywhere; }
.role { font-weight: 600; font-size: 15px; margin-top: 2px; }
.bio { color: #45525F; margin-top: 2px; }
.people { list-style: none; margin: 0 !important; padding: 0 !important; columns: 2; column-gap: 32px; }
.people li { display: flex; flex-direction: column; padding: 9px 0; margin: 0 !important;
  border-bottom: 1px solid #D5DCE3; break-inside: avoid; }
.people span { color: #5A6776; font-size: 15px; }
.st-key-top_card, [data-testid="stExpander"] details { background: #FFF; }
.tag { white-space: nowrap; font-size: 14px; font-weight: 600; padding: 4px 11px; border-radius: 6px; }
.talk-now { background: #0B6B5D; color: #FFF; }
.nurture { background: #FBE9C6; color: #6B4300; }
.skip { background: #E4E9ED; color: #45525F; }
.swap { display: grid; grid-template-columns: 1fr 1fr; margin: 20px 0 16px;
  border: 1px solid #D5DCE3; border-radius: 8px; overflow: hidden; }
.swap > div { padding: 14px 16px; }
.swap .give { background: #E3F1EE; }
.swap .get { border-left: 1px solid #D5DCE3; }
.swap b, .why b { display: block; font-size: 14px; margin-bottom: 3px; }
.why { margin-bottom: 4px; line-height: 1.5; }
@media (max-width: 640px) {
  .swap { grid-template-columns: 1fr; }
  .swap .get { border-left: 0; border-top: 1px solid #D5DCE3; }
  .head { flex-wrap: wrap; }
  .people { columns: 1; }
}
</style>
"""
VIEWS = {"queue": "待联系", "later": "Later", "sent": "已发送", "skipped": "已跳过"}

state = st.session_state
state.setdefault("queue", None)
state.setdefault("status", {})
state.setdefault("drafts", {})
state.setdefault("notice", None)
state.setdefault("run", 0)

followers = load("mock_profiles")
sample_profile = load("my_profile")


def generate(profile, use_saved):
    notice = None
    if use_saved:
        queue = build_queue(load("cached_results"), followers)
        notice = "当前显示的是缓存结果，按示例 profile 生成。"
    else:
        try:
            queue = fetch_queue(profile, followers)
            missing = len(followers) - len(queue)
            if missing:
                notice = f"{len(followers)} 人中有 {missing} 人没有返回可用结果。"
        except BackendError as err:
            queue = build_queue(load("cached_results"), followers)
            notice = f"实时打分失败：{str(err).rstrip('。')} 。当前显示的是缓存结果，按示例 profile 生成。"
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
        st.toast(f"DM 已复制，去 X 粘贴发给 {handle}", icon=":material/content_copy:")


def restore(handle):
    state.status.pop(handle, None)


def person_html(p):
    e = {k: escape(v) for k, v in p.items() if isinstance(v, str)}
    tag_class = p["priority_tag"].lower().replace(" ", "-")
    return f"""
    <div class="head">
      <div class="score" title="匹配分，满分 100">{p["match_score"]}</div>
      <div class="who">
        <div class="name">{e["name"]} <span class="handle">{e["handle"]}</span></div>
        <div class="role">{e.get("role", "")} · {e.get("location", "")}</div>
        <div class="bio">{e["bio"] or "没有简介"}</div>
      </div>
      <span class="tag {tag_class}">{e["priority_tag"]}</span>
    </div>
    <div class="swap">
      <div class="give"><b>你能给对方</b>{e["i_can_offer"]}</div>
      <div class="get"><b>对方能给你</b>{e["they_can_offer"]}</div>
    </div>
    <div class="why"><b>为什么联系</b>{e["reason"]}</div>
    """


def person_body(p, view):
    handle = p["handle"]
    st.html(person_html(p))
    with st.popover("最近 3 条帖子", type="tertiary"):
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
        st.button("放回待联系", key=f"back_{handle}", on_click=restore, args=(handle,))


st.html(CSS)
left, right = st.columns([1, 2.1], gap="large")

with left:
    st.html('<div class="brand">Orbit</div><div class="sub">从 follower 里找到最值得聊的人</div>')
    identity = st.text_area("我是谁", sample_profile["identity"], height=110)
    goals = st.text_area("我想要什么", sample_profile["goals"], height=110)
    offers = st.text_area("我能提供什么", sample_profile["offers"], height=110)
    use_saved = st.toggle("使用缓存结果", help="不调用后端，现场断网时用。")
    clicked = st.button(f"给 {len(followers)} 个 follower 排序", type="primary", width="stretch")

with right:
    if clicked:
        profile = {"identity": identity.strip(), "goals": goals.strip(), "offers": offers.strip()}
        if all(profile.values()):
            with st.spinner(f"正在阅读 {len(followers)} 个人的简介和帖子"):
                generate(profile, use_saved)
        else:
            st.error("请先填完左边三项。")

    if state.queue is None:
        st.subheader(f"{len(followers)} 个 follower，还没排序")
        st.write("确认左边的 profile，然后开始排序，看看先联系谁、为什么。")
        rows = "".join(
            f'<li><b>{escape(f["name"])}</b><span>{escape(f.get("role", ""))}</span></li>' for f in followers
        )
        st.html(f'<ul class="people">{rows}</ul>')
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
            st.info("都处理完了。" if view == "queue" else "这里还没有人。")
        for i, p in enumerate(people):
            if i == 0:
                with st.container(border=True, key="top_card"):
                    person_body(p, view)
            else:
                label = f"**{p['match_score']}** \u2003{p['name']} \u2003:gray[{p['priority_tag']} · {p.get('role', '')}]"
                with st.expander(label, key=f"row_{state.run}_{view}_{p['handle']}"):
                    person_body(p, view)
