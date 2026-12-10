"""Editable DM with Send / Later / Skip. It is a component so one click can reach the clipboard."""
import streamlit as st

HTML = """
<div class="box">
  <div class="top"><label for="dm">第一条 DM</label><span id="count"></span></div>
  <textarea id="dm" rows="4"></textarea>
  <div class="row">
    <button id="send" class="primary">Send</button>
    <button id="later">Later</button>
    <button id="skip">Skip</button>
    <button id="copy" class="quiet">复制 DM</button>
  </div>
  <div id="note" role="status"></div>
</div>
"""

CSS = """
.box { font-family: var(--st-font); color: var(--st-text-color); }
.top { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 6px; }
label { font-weight: 600; }
#count { color: #5A6776; font-variant-numeric: tabular-nums; }
#count.over { color: #B3261E; font-weight: 600; }
textarea { box-sizing: border-box; width: 100%; resize: vertical; padding: 12px 14px;
  font: inherit; font-size: 16px; line-height: 1.5; color: inherit; background: #FFF;
  border: 1px solid #D5DCE3; border-radius: 8px; }
.row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
button { font: inherit; font-size: 15px; font-weight: 600; min-height: 42px; padding: 0 18px;
  color: inherit; background: #FFF; border: 1px solid #B9C3CD; border-radius: 8px; cursor: pointer; }
button:hover { background: #EDF1F4; }
button.primary { background: var(--st-primary-color); border-color: var(--st-primary-color);
  color: #FFF; padding: 0 28px; }
button.primary:hover { background: #08564B; }
button.quiet { margin-left: auto; border-color: transparent; color: var(--st-primary-color); }
button:disabled { opacity: .45; cursor: not-allowed; }
:is(button, textarea):focus-visible { outline: 2px solid var(--st-primary-color); outline-offset: 2px; }
#note { font-size: 14px; color: #B3261E; }
#note:not(:empty) { margin-top: 8px; }
"""

JS = """
export default function ({ data, parentElement, setTriggerValue }) {
  const $ = (id) => parentElement.querySelector('#' + id);
  const dm = $('dm'), count = $('count'), note = $('note');

  const refresh = () => {
    const n = dm.value.length;
    count.textContent = n + ' / 280';
    count.className = n > 280 ? 'over' : '';
    $('send').disabled = $('copy').disabled = !dm.value.trim();
  };
  // Streamlit calls this again on every rerun, so keep edits unless the draft itself changed.
  if (dm.dataset.source !== data.dm) {
    dm.value = dm.dataset.source = data.dm;
  }
  refresh();
  dm.oninput = refresh;

  const copy = async () => {
    try { await navigator.clipboard.writeText(dm.value); return true; }
    catch { dm.focus(); dm.select(); return document.execCommand('copy'); }
  };
  const act = (type) => setTriggerValue('action', { type, draft: dm.value });
  const failed = () => { note.textContent = '复制失败，请手动选中文字复制。'; };

  $('copy').onclick = async () => {
    if (!(await copy())) return failed();
    note.textContent = '';
    $('copy').textContent = '已复制';
    setTimeout(() => { $('copy').textContent = '复制 DM'; }, 1500);
  };
  $('send').onclick = async () => ((await copy()) ? act('sent') : failed());
  $('later').onclick = () => act('later');
  $('skip').onclick = () => act('skipped');
}
"""

dm_box = st.components.v2.component("orbit_dm_box", html=HTML, css=CSS, js=JS)
