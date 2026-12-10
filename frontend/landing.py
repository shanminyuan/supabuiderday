"""The story page under the opening animation. It does the pitch's job: problem, insight, how it works,
the result on the sample data, what you get, then one button into the real product.
Every name, score and quote comes from the sample data, so the page never claims more than the demo shows."""
from collections import Counter
from html import escape

SERIF = "Newsreader, 'Iowan Old Style', Georgia, serif"
MONO = "'JetBrains Mono', ui-monospace, Menlo, monospace"

CSS = f"""
<style>
.stApp {{ background: radial-gradient(1100px 620px at 12% 0, rgba(184,205,232,.5), transparent 70%), #FAFAFB; }}
[data-testid="stHeader"] {{ display: none; }}
.block-container {{ max-width: none; padding: 0 0 4rem; }}
.lp {{ max-width: 1180px; margin: 0 auto; padding: 120px 32px 0; color: #16181D; scroll-margin-top: 40px; }}
.lp h2 {{ font-family: {SERIF}; font-weight: 400; font-size: clamp(36px, 4.6vw, 58px); line-height: 1.04;
  letter-spacing: -.025em; margin: 0; padding: 0; text-wrap: balance; color: inherit; }}
.lp h3 {{ font-family: {SERIF}; font-weight: 400; font-size: clamp(24px, 2.4vw, 32px); line-height: 1.12;
  letter-spacing: -.02em; margin: 0; padding: 0; text-wrap: balance; color: inherit; }}
.lp p {{ margin: 0; font-size: 18px; line-height: 1.6; color: #4B5563; }}
.lp-tag {{ display: flex; align-items: center; gap: 10px; margin-bottom: 18px; font-family: {MONO}; font-size: 13px;
  letter-spacing: .16em; text-transform: uppercase; color: #6B7280; }}
.lp-tag::before {{ content: ""; width: 12px; height: 12px; border-radius: 50%; box-shadow: inset 0 0 0 2.5px #C9D6F0; }}
.lp-split {{ display: grid; grid-template-columns: 1.1fr 1fr; gap: 64px; align-items: end; margin-bottom: 56px; }}
.lp-center {{ text-align: center; max-width: 760px; margin: 0 auto 56px; }}
.lp-center .lp-tag {{ justify-content: center; }}
.lp-center p {{ margin-top: 18px; }}
.lp-card {{ background: #FFF; border-radius: 18px; box-shadow: 0 0 0 1px #E8EBF0, 0 10px 30px rgba(30,40,60,.05); }}

/* 01 the problem */
.vs {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
.vs > .lp-card {{ padding: 34px 34px 18px; display: flex; flex-direction: column; }}
.vs h3 {{ margin-bottom: 26px; min-height: 2.3em; }}
.vs .art {{ flex: 1; border-radius: 12px; min-height: 340px; display: grid; place-items: center; padding: 26px; }}
.old {{ background: #F5F6F8 radial-gradient(#DADFE7 1px, transparent 1.2px) 0 0 / 14px 14px; }}
.old-flow {{ display: grid; grid-template-columns: auto 1fr; gap: 26px; align-items: center; width: 100%; max-width: 440px; }}
.old-src {{ background: #FFF; border-radius: 12px; padding: 14px 16px; box-shadow: 0 0 0 1px #E3E6EB; font-size: 14px; line-height: 1.35; }}
.old-src b {{ display: block; font-family: {SERIF}; font-size: 34px; font-weight: 400; line-height: 1; }}
.old-src span {{ color: #6B7280; }}
.old-steps {{ display: grid; gap: 8px; position: relative; padding-left: 22px; border-left: 1.5px dashed #C3CAD6; }}
.old-steps div {{ position: relative; display: grid; grid-template-columns: 42px 1fr; align-items: center; column-gap: 12px;
  background: #FFF; border-radius: 10px; padding: 9px 12px; box-shadow: 0 0 0 1px #E3E6EB; font-size: 14.5px; line-height: 1.25; }}
.old-steps div::before {{ content: ""; position: absolute; left: -23px; top: 50%; width: 22px; border-top: 1.5px dashed #C3CAD6; }}
.old-steps i {{ grid-row: span 2; font: 600 10.5px/1 {MONO}; font-style: normal; text-align: center; padding: 7px 0; border-radius: 6px; }}
.old-steps small {{ color: #9CA3AF; font-size: 13px; }}
.c1 {{ background: #E8EEFC; color: #4062B8; }} .c2 {{ background: #F3E8FC; color: #7A45B0; }} .c3 {{ background: #FCEFE3; color: #B4621F; }}
.c4 {{ background: #E6F5EE; color: #2F7D58; }} .c5 {{ background: #FCE8EC; color: #B33A55; }}
.new {{ background: radial-gradient(70% 80% at 20% 10%, #DCE6FA, transparent 70%), radial-gradient(60% 70% at 90% 90%, #EADCF5, transparent 70%), #EEF1F8; }}
.queue {{ width: 100%; max-width: 380px; background: #FFF; border-radius: 16px; padding: 10px; box-shadow: 0 18px 40px rgba(40,50,90,.16); }}
.queue header {{ display: flex; justify-content: space-between; padding: 6px 8px 10px; font: 500 12px/1 {MONO}; letter-spacing: .12em;
  text-transform: uppercase; color: #6B7280; }}
.qrow {{ display: grid; grid-template-columns: 44px 1fr auto; gap: 12px; align-items: center; padding: 8px; border-radius: 10px; }}
.qrow + .qrow {{ border-top: 1px solid #F0F2F5; }}
.qrow img {{ width: 44px; height: 44px; border-radius: 10px; object-fit: cover; }}
.qrow b {{ display: block; font-size: 15px; font-weight: 600; }}
.qrow small {{ color: #6B7280; font-size: 13px; }}
.qrow .s {{ font-family: {SERIF}; font-size: 30px; line-height: 1; text-align: right; }}
.pill {{ display: inline-block; font-size: 12px; font-weight: 600; padding: 2px 9px; border-radius: 999px; white-space: nowrap; }}
.pill.talk-now {{ background: #16181D; color: #FFF; }} .pill.nurture {{ box-shadow: inset 0 0 0 1px #D1D5DB; color: #374151; }}
.pill.skip {{ background: #EEF0F3; color: #6B7280; }}
.queue footer {{ padding: 10px 8px 4px; font-size: 13px; color: #6B7280; }}
.vs .note {{ margin-top: 16px; font-size: 14.5px; color: #6B7280; }}

/* 02 the insight */
.photos {{ display: grid; grid-template-columns: 1fr 1fr 2.7fr 1fr; gap: 12px; height: 470px; }}
.photos figure {{ position: relative; margin: 0; border-radius: 16px; overflow: hidden; background: #E8EBF0; }}
.photos img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.photos figcaption {{ position: absolute; left: 14px; right: 10px; bottom: 12px; color: #FFF; font-size: 14px; line-height: 1.25; z-index: 1; }}
.photos figcaption b {{ display: block; font-size: 15px; }}
.photos figure::after {{ content: ""; position: absolute; inset: 0; background: linear-gradient(transparent 55%, rgba(0,0,0,.6)); }}
.read {{ position: absolute; z-index: 2; left: 28px; bottom: 28px; width: min(320px, 70%); display: grid; gap: 8px; }}
.read .live {{ justify-self: start; display: flex; align-items: center; gap: 8px; padding: 7px 14px; border-radius: 999px;
  background: rgba(22,24,29,.55); color: #FFF; font-size: 14px; backdrop-filter: blur(8px); }}
.read .live::before {{ content: ""; width: 8px; height: 8px; border-radius: 50%; background: #6EE7A8; }}
.metric {{ background: #FFF; border-radius: 12px; padding: 11px 15px 12px; box-shadow: 0 8px 20px rgba(0,0,0,.12); }}
.metric div {{ display: flex; justify-content: space-between; gap: 12px; font-size: 16px; }}
.metric span {{ color: #4B5563; font-size: 14.5px; }}
.bar {{ display: grid; grid-template-columns: repeat(10, 1fr); gap: 4px; margin-top: 9px; }}
.bar i {{ height: 4px; border-radius: 2px; background: #E5E7EB; }}
.bar i.on {{ background: #6F87E8; }}
.photos figure.wide::after {{ background: linear-gradient(transparent 35%, rgba(0,0,0,.35)); }}
.photos figure.wide figcaption {{ left: auto; right: 18px; text-align: right; }}

/* 03 how it works */
.how {{ display: grid; grid-template-columns: .9fr 1.1fr; gap: 56px; align-items: center; padding: 56px; border-radius: 26px;
  background: radial-gradient(80% 70% at 100% 0, rgba(91,141,239,.22), transparent 70%), #121722; color: #F3F4F6; }}
.how .lp-tag {{ color: #9AA6BD; }}
.how .lp-tag::before {{ box-shadow: inset 0 0 0 2.5px #5B8DEF; }}
.how p {{ color: #B7C0D1; margin-top: 20px; }}
.how ol {{ margin: 28px 0 32px; padding: 0; list-style: none; counter-reset: n; display: grid; gap: 14px; }}
.how li {{ counter-increment: n; display: grid; grid-template-columns: 34px 1fr; gap: 12px; color: #D6DCE8; font-size: 16px; line-height: 1.5; }}
.how li::before {{ content: counter(n, decimal-leading-zero); font: 500 13px/1.9 {MONO}; color: #7D8AA5; }}
.how a.go {{ display: inline-flex; align-items: center; gap: 8px; padding: 13px 24px; border-radius: 999px; background: #FFF; color: #16181D;
  font-size: 16px; font-weight: 600; text-decoration: none; }}
.how a.go:hover {{ background: #E8EEFC; }}
.pipe {{ border-radius: 18px; padding: 18px; background: #0C1019 radial-gradient(rgba(255,255,255,.07) 1px, transparent 1.2px) 0 0 / 16px 16px;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.08); }}
.pipe header {{ display: flex; justify-content: space-between; align-items: center; padding: 4px 6px 16px; font-size: 16px; color: #E5E7EB; }}
.pipe header span {{ color: #8B95A8; }}
.pipe header em {{ font-style: normal; font-size: 13px; padding: 5px 12px; border-radius: 999px; background: #FFF; color: #16181D; font-weight: 600; }}
.node {{ background: #161C28; border-radius: 12px; padding: 13px 15px; box-shadow: inset 0 0 0 1px rgba(255,255,255,.1); }}
.node b {{ display: block; font-size: 15px; font-weight: 600; color: #F3F4F6; }}
.node span {{ display: block; margin-top: 4px; font-size: 13.5px; line-height: 1.45; color: #9AA6BD; }}
.node.hot {{ box-shadow: inset 0 0 0 1px #6F87E8, 0 0 0 4px rgba(111,135,232,.14); }}
.chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }}
.chips i {{ font-style: normal; font-size: 12px; padding: 3px 10px; border-radius: 999px; background: rgba(255,255,255,.07); color: #C9D1E0;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.1); }}
.chips i.ok {{ color: #86EFAC; }}
.stem {{ width: 1px; height: 18px; margin: 0 auto; background: rgba(255,255,255,.28); }}
.fork {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; position: relative; }}
.fork::before {{ content: ""; position: absolute; left: 25%; right: 25%; top: -18px; height: 18px;
  border: 1px solid rgba(255,255,255,.28); border-bottom: 0; border-radius: 10px 10px 0 0; }}
.join {{ position: relative; height: 18px; }}
.join::before {{ content: ""; position: absolute; left: 25%; right: 25%; top: 0; height: 18px;
  border: 1px solid rgba(255,255,255,.28); border-top: 0; border-radius: 0 0 10px 10px; }}
.start {{ display: block; width: max-content; margin: 0 auto; padding: 7px 16px; border-radius: 9px; font-size: 14px; color: #E5E7EB;
  background: #161C28; box-shadow: inset 0 0 0 1px rgba(255,255,255,.12); }}

/* 04 the result */
.board {{ max-width: 980px; margin: 0 auto; }}
.brow {{ display: grid; grid-template-columns: 52px 220px 1fr 64px; gap: 22px; align-items: center; padding: 16px 18px;
  border-bottom: 1px dashed #DDE1E8; }}
.brow:first-child {{ background: #FFF; border-radius: 14px; border-bottom-color: transparent; box-shadow: 0 0 0 1px #E8EBF0; }}
.brow img {{ width: 52px; height: 52px; border-radius: 12px; object-fit: cover; }}
.brow b {{ display: block; font-size: 18px; font-weight: 500; letter-spacing: -.01em; }}
.brow > div {{ min-width: 0; }}
.brow small {{ display: block; color: #6B7280; font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.track {{ height: 12px; border-radius: 999px; background: #F1F2F6; box-shadow: inset 0 0 0 1px #E6E8EE; overflow: hidden; }}
.track i {{ display: block; height: 100%; border-radius: inherit; background: linear-gradient(90deg, #B8C8F4, #D7C9F1 60%, #F2D6C8); }}
.brow .n {{ font-family: {SERIF}; font-size: 32px; text-align: right; }}
.board-note {{ text-align: center; margin-top: 22px; font: 13px {MONO}; letter-spacing: .08em; color: #9CA3AF; text-transform: uppercase; }}

/* 05 what you get */
.three {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
.three > .lp-card {{ padding: 30px 30px 26px; display: flex; flex-direction: column; }}
.three .lp-tag {{ font-size: 12px; margin-bottom: 14px; }}
.three h4 {{ margin: 0 0 10px; font-size: 22px; font-weight: 600; letter-spacing: -.015em; line-height: 1.25; }}
.three p {{ font-size: 16px; }}
.three .art {{ margin-top: 24px; flex: 1; min-height: 250px; border-radius: 12px; background: #F6F7F9; padding: 22px;
  display: flex; flex-direction: column; justify-content: center; gap: 14px; }}
.tags {{ display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; }}
.tags span {{ display: inline-flex; align-items: center; gap: 6px; font-size: 13px; padding: 4px 11px; border-radius: 999px; background: #FFF;
  box-shadow: 0 0 0 1px #E3E6EB; color: #374151; }}
.tags span::before {{ content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--d, #6F87E8); }}
.big {{ text-align: center; font-family: {SERIF}; font-size: 96px; line-height: .9; letter-spacing: -.03em; }}
.big + small {{ display: block; text-align: center; color: #6B7280; font-size: 14px; }}
.quote {{ font-family: {SERIF}; font-size: 21px; line-height: 1.4; color: #374151; }}
.quote mark {{ background: none; color: #16181D; text-decoration: underline 2px #E07A5F; text-underline-offset: 4px; }}
.art .why {{ font-size: 14px; color: #6B7280; line-height: 1.5; }}
.dm {{ background: #FFF; border-radius: 14px 14px 14px 4px; padding: 14px 16px; font-size: 14.5px; line-height: 1.5; color: #374151;
  box-shadow: 0 0 0 1px #E3E6EB, 0 6px 16px rgba(30,40,60,.06); }}
.dm-foot {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; font-size: 13px; color: #6B7280; }}
.dm-foot span {{ display: flex; gap: 6px; }}
.dm-foot i {{ font-style: normal; padding: 4px 12px; border-radius: 999px; background: #FFF; box-shadow: 0 0 0 1px #E3E6EB; color: #374151; }}
.dm-foot i:first-child {{ background: #16181D; color: #FFF; box-shadow: none; }}

/* 06 in numbers */
.nums {{ display: grid; grid-template-columns: 1.5fr repeat(4, 1fr); gap: 12px; }}
.nums > div {{ background: #FFF; border-radius: 16px; padding: 26px 24px; min-height: 230px; display: flex; flex-direction: column;
  justify-content: space-between; box-shadow: 0 0 0 1px #E8EBF0; }}
.nums > div:first-child {{ background: #F2F4F8; box-shadow: none; }}
.nums strong {{ font-family: {SERIF}; font-weight: 400; font-size: 64px; line-height: 1; letter-spacing: -.03em; }}
.nums span {{ font-size: 16px; color: #4B5563; line-height: 1.4; }}
.nums h3 {{ font-size: 34px; }}

/* 07 try it */
.try {{ text-align: center; padding-bottom: 8px; }}
.try .lp-tag {{ justify-content: center; }}
.try h2 {{ font-size: clamp(42px, 5.4vw, 72px); }}
.try p {{ margin: 18px auto 0; max-width: 560px; }}
.st-key-cta {{ align-self: center; margin-top: 12px; }}
.st-key-cta button {{ min-height: 54px; padding: 0 34px; border-radius: 999px; font-size: 17px; box-shadow: 0 10px 24px rgba(22,24,29,.18); }}
.st-key-cta button, .st-key-cta button * {{ color: #FFF; font-weight: 600; }}
.st-key-cta button:hover {{ background: #2E323B; border-color: #2E323B; }}
.lp-foot {{ text-align: center; color: #9CA3AF; font-size: 14px; margin-top: 10px; }}

@media (max-width: 860px) {{
  .lp {{ padding: 84px 20px 0; }}
  .lp-split, .vs, .how, .three {{ grid-template-columns: 1fr; gap: 20px; }}
  .how {{ padding: 30px 22px; }}
  .photos {{ grid-template-columns: 1fr; height: auto; }}
  .photos figure {{ display: none; }}
  .photos figure.wide {{ display: block; height: 440px; }}
  .brow {{ grid-template-columns: 44px 1fr 48px; gap: 14px; }}
  .vs > .lp-card {{ padding: 24px 20px 16px; min-width: 0; }}
  .vs .art {{ padding: 16px; min-height: 0; }}
  .old-flow {{ grid-template-columns: 1fr; gap: 14px; }}
  .old-src {{ justify-self: start; }}
  .brow .track {{ grid-column: 1 / -1; grid-row: 2; }}
  .brow img {{ width: 44px; height: 44px; }}
  .nums {{ grid-template-columns: 1fr 1fr; }}
  .nums > div:first-child {{ grid-column: 1 / -1; min-height: 0; gap: 16px; }}
  .nums > div {{ min-height: 170px; }}
}}
</style>
"""


def _img(person):
    return escape(f"app/static/{person['handle'].lstrip('@')}.jpg")


def _bar(filled, total=10):
    return '<div class="bar">' + "".join(f'<i class="{"on" if k < filled else ""}"></i>' for k in range(total)) + "</div>"


def _tag_class(tag):
    return tag.lower().replace(" ", "-")


def story_html(queue):
    """queue: ranked sample results, best first."""
    e = escape
    top, total = queue[0], len(queue)
    tags = Counter(p["priority_tag"] for p in queue)
    posts = sum(len(p.get("posts", [])) for p in queue)

    # The reason quotes a post in curly quotes; underline that phrase inside the post it came from.
    quoted = top["reason"].split("“", 1)[-1].split("”", 1)[0]
    source = next((post for post in top["posts"] if quoted and quoted in post), top["posts"][0])
    post_no = top["posts"].index(source) + 1
    marked = e(source).replace(e(quoted), f"<mark>{e(quoted)}</mark>", 1)

    queue_rows = "".join(
        f'<div class="qrow"><img src="{_img(p)}" alt=""><div><b>{e(p["name"])}</b>'
        f'<span class="pill {_tag_class(p["priority_tag"])}">{e(p["priority_tag"])}</span></div>'
        f'<div class="s">{p["match_score"]}</div></div>'
        for p in queue[:3]
    )
    side = [queue[1], queue[2], top, queue[3]]
    photos = "".join(
        f'<figure class="{"wide" if p is top else ""}"><img src="{_img(p)}" alt="">'
        f'<figcaption><b>{e(p["name"])}</b>{e(p.get("location", ""))}</figcaption>'
        + (
            f'<div class="read"><div class="live">Reading {e(p["name"].split()[0])}’s posts</div>'
            f'<div class="metric"><div>Match score <span>{p["match_score"]} / 100</span></div>{_bar(p["match_score"] // 10)}</div>'
            f'<div class="metric"><div>Evidence <span>Post {post_no} of {len(p["posts"])} quoted</span></div>{_bar(1, len(p["posts"]))}</div>'
            f'<div class="metric"><div>Next step <span>{e(p["priority_tag"])}</span></div></div></div>'
            if p is top else ""
        )
        + "</figure>"
        for p in side
    )
    board = "".join(
        f'<div class="brow"><img src="{_img(p)}" alt=""><div><b>{e(p["name"])}</b><small>{e(p.get("role", ""))}</small></div>'
        f'<div class="track"><i style="width:{p["match_score"]}%"></i></div><div class="n">{p["match_score"]}</div></div>'
        for p in queue[:5]
    )

    return f"""
<section class="lp" id="problem">
  <div class="lp-split">
    <div><div class="lp-tag">01 — The problem</div><h2>Your next collaborator already follows you.</h2></div>
    <p>Founders, investors, students and creators follow you every week. Most never hear from you, because finding
    the few worth messaging means opening every profile, reading their posts and writing each message from scratch.
    So the list just grows.</p>
  </div>
  <div class="vs">
    <div class="lp-card">
      <div class="lp-tag">Today</div>
      <h3>Twenty tabs, sixty posts and a lot of guessing</h3>
      <div class="art old"><div class="old-flow">
        <div class="old-src"><b>{total}</b><span>new followers</span></div>
        <div class="old-steps">
          <div><i class="c1">BIO</i><b>Open each profile</b><small>by hand</small></div>
          <div><i class="c2">POST</i><b>Read recent posts</b><small>by hand</small></div>
          <div><i class="c3">FIT</i><b>Guess who fits</b><small>by gut feeling</small></div>
          <div><i class="c4">DM</i><b>Write every message</b><small>from scratch</small></div>
          <div><i class="c5">LOG</i><b>Track who you wrote to</b><small>in a notes app</small></div>
        </div>
      </div></div>
      <div class="note">Most people stop after the first few profiles.</div>
    </div>
    <div class="lp-card">
      <div class="lp-tag">With Orbit</div>
      <h3>One ranked queue, each with a reason and a first message</h3>
      <div class="art new"><div class="queue">
        <header><span>To contact</span><span>{total} ranked</span></header>
        {queue_rows}
        <footer>+ {total - 3} more, best match first</footer>
      </div></div>
      <div class="note">You decide who to message. Orbit does the reading.</div>
    </div>
  </div>
</section>

<section class="lp" id="insight">
  <div class="lp-split">
    <div><div class="lp-tag">02 — The insight</div><h2>There is more to a follower than a follow.</h2></div>
    <p>A good first message is an exchange: something you can do for them, and something they can do for you.
    The evidence is already public, in their bio and their last few posts. Orbit reads it and shows its working.</p>
  </div>
  <div class="photos">{photos}</div>
</section>

<section class="lp" id="how">
  <div class="how">
    <div>
      <div class="lp-tag">03 — How it works</div>
      <h2>From your profile to a first message in one run</h2>
      <p>You describe yourself once. Orbit does the rest for every follower.</p>
      <ol>
        <li>Tell Orbit who you are, what you want and what you can offer.</li>
        <li>It reads each follower’s bio and three recent posts.</li>
        <li>It scores the match both ways and tags the next step.</li>
        <li>It drafts a first message that quotes their own words.</li>
      </ol>
      <a class="go" href="#try">Try it on {total} followers →</a>
    </div>
    <div class="pipe">
      <header><div>Orbit <span>/ Ranking run</span></div><em>{total} followers</em></header>
      <div class="start">⚑ Your profile</div>
      <div class="stem"></div>
      <div class="node"><b>Read every follower</b><span>Bio plus their three most recent posts.</span>
        <div class="chips"><i>Bio</i><i>Role</i><i>{posts} posts</i></div></div>
      <div class="stem"></div><div style="height:18px"></div>
      <div class="fork">
        <div class="node"><b>What you can offer</b><span>Where your skills meet their need.</span></div>
        <div class="node"><b>What they can offer</b><span>Where their experience meets your goal.</span></div>
      </div>
      <div class="join"></div>
      <div class="node hot"><b>Score and tag</b><span>0–100 for the match, then the next step.</span>
        <div class="chips"><i>{tags.get("Talk now", 0)} Talk now</i><i>{tags.get("Nurture", 0)} Nurture</i><i>{tags.get("Skip", 0)} Skip</i></div></div>
      <div class="stem"></div>
      <div class="node"><b>Draft the first message</b><span>Under 280 characters, citing a real post.</span>
        <div class="chips"><i class="ok">● Quote checked against the post</i></div></div>
    </div>
  </div>
</section>

<section class="lp" id="result">
  <div class="lp-center">
    <div class="lp-tag">04 — The result</div>
    <h2>See who rises to the top</h2>
    <p>Every follower gets a score out of 100 for how much you can do for each other.
    This is the sample run for a student builder in London.</p>
  </div>
  <div class="board">{board}</div>
  <div class="board-note">Top 5 of {total} · fictional accounts · simulated scores</div>
</section>

<section class="lp" id="features">
  <div class="lp-split">
    <div><div class="lp-tag">05 — What you get</div><h2>Three answers for every follower</h2></div>
    <p>Who to talk to, why them, and what to say first. Then Send, Later or Skip, and the queue moves on.</p>
  </div>
  <div class="three">
    <div class="lp-card">
      <div class="lp-tag">Match score</div>
      <h4>Who to talk to first</h4>
      <p>A score both ways, plus a clear next step for each person.</p>
      <div class="art">
        <div class="tags"><span>Talk now</span><span style="--d:#E0A458">Nurture</span><span style="--d:#C4C9D2">Skip</span></div>
        <div class="big">{top["match_score"]}</div><small>{e(top["name"])} · {e(top["priority_tag"])}</small>
      </div>
    </div>
    <div class="lp-card">
      <div class="lp-tag">Grounded reason</div>
      <h4>Why them, in their own words</h4>
      <p>Each reason quotes one of their posts, so you can check it in a second.</p>
      <div class="art">
        <div class="tags"><span>Bio</span><span style="--d:#E07A5F">Post {post_no}</span></div>
        <div class="quote">“{marked}”</div>
        <div class="why">{e(top["reason"])}</div>
      </div>
    </div>
    <div class="lp-card">
      <div class="lp-tag">First message</div>
      <h4>What to say first</h4>
      <p>A short draft you can edit, copy, or send by email.</p>
      <div class="art">
        <div class="dm">{e(top["first_dm"])}</div>
        <div class="dm-foot"><span><i>Send</i><i>Later</i><i>Skip</i></span>{len(top["first_dm"])} / 280</div>
      </div>
    </div>
  </div>
</section>

<section class="lp" id="numbers">
  <div class="nums">
    <div><div class="lp-tag">06 — In numbers</div><h3>What one run covers</h3></div>
    <div><strong>{total}</strong><span>followers ranked</span></div>
    <div><strong>{posts}</strong><span>recent posts read</span></div>
    <div><strong>{tags.get("Talk now", 0)}</strong><span>worth a message right now</span></div>
    <div><strong>280</strong><span>characters at most per first message</span></div>
  </div>
</section>

<section class="lp try" id="try">
  <div class="lp-tag">07 — Try it</div>
  <h2>Who should you talk to first?</h2>
  <p>Rank the {total} sample followers and get a reason and a first message for each one.</p>
</section>
"""
