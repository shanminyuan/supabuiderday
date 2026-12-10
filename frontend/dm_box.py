"""Editable DM with Send / Later / Skip. It is a component so one click can reach the clipboard."""
import streamlit as st

HTML = """
<div class="box">
  <div class="top"><label for="dm">First DM</label><span id="count"></span></div>
  <textarea id="dm" rows="4"></textarea>
  <div class="row">
    <button id="send" class="primary">Send</button>
    <button id="later">Later</button>
    <button id="skip">Skip</button>
    <button id="copy" class="quiet">Copy DM</button>
  </div>
  <div id="note" role="status"></div>
</div>
"""

CSS = """
.box { font-family: var(--st-font); color: #16181D; }
.top { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 8px; }
label { font-weight: 600; }
#count { color: #6B7280; font-variant-numeric: tabular-nums; }
#count.over { color: #C62828; font-weight: 600; }
textarea { box-sizing: border-box; width: 100%; resize: vertical; padding: 14px 16px;
  font: inherit; font-size: 16px; line-height: 1.5; color: inherit; background: #FFF;
  border: 1px solid #E3E6EB; border-radius: 14px; }
.row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
button { font: inherit; font-size: 15px; font-weight: 600; min-height: 44px; padding: 0 20px;
  color: inherit; background: #FFF; border: 0; box-shadow: 0 0 0 1px #E3E6EB; border-radius: 999px; cursor: pointer; }
button:hover { background: #F2F4F7; }
button.primary { background: #16181D; color: #FFF; padding: 0 32px; box-shadow: none; }
button.primary:hover { background: #2E323B; }
button.quiet { margin-left: auto; background: none; box-shadow: none; color: #6B7280; }
button.quiet:hover { color: #16181D; }
button:disabled { opacity: .4; cursor: not-allowed; }
:is(button, textarea):focus-visible { outline: 2px solid #5B8DEF; outline-offset: 2px; }
#note { font-size: 14px; color: #C62828; }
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
  const failed = () => { note.textContent = 'Could not copy. Select the text and copy it manually.'; };

  $('copy').onclick = async () => {
    if (!(await copy())) return failed();
    note.textContent = '';
    $('copy').textContent = 'Copied';
    setTimeout(() => { $('copy').textContent = 'Copy DM'; }, 1500);
  };
  $('send').onclick = async () => ((await copy()) ? act('sent') : failed());
  $('later').onclick = () => act('later');
  $('skip').onclick = () => act('skipped');
}
"""

dm_box = st.components.v2.component("orbit_dm_box", html=HTML, css=CSS, js=JS)
