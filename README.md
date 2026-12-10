# Orbit · Follower Outreach Queue

**Turn a follower list into conversations worth starting.**

Reading every new follower's profile takes time. Orbit helps answer three questions: who should I talk to, what could we offer each other, and how do I start? Add your identity, goals, and what you can offer; explore a ranked queue with mutual value, evidence from a bio or post, and an editable first DM.

> **Hackathon demo — sign-in required, no AI API key required.** Accounts and saved queues use Supabase. All 20 accounts, bios, and posts are fictional. The default scores, reasons, and DMs are hand-authored examples, not live AI output or real X followers. Editing your profile does not recalculate these cached results.

## Quick start: the Streamlit app

The current product frontend is the **Streamlit app in `frontend/`**, developed with Claude. The Node backend is optional: the default demo runs without it.

You need Python with pip and venv. The backend additionally needs Node.js 22+; it was verified with Node 24.

The complete implementation is on the [development branch in PR #1](https://github.com/shanminyuan/supabuiderday/pull/1), not yet merged into `main`:

```sh
git clone --branch devin/1796930400-orbit-matching https://github.com/shanminyuan/supabuiderday.git
cd supabuiderday/frontend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SUPABASE_URL=https://qgazmgwhanskvkvjbpco.supabase.co
export SUPABASE_PUBLISHABLE_KEY=sb_publishable_...   # Supabase dashboard → Project Settings → API Keys
python -m streamlit run app.py
```

Open **http://localhost:8501**, then create an account or sign in. Run Streamlit from `frontend/` so its theme and static assets are loaded. Keep `BACKEND_URL` unset for a keyless demo. If you previously configured it, run `unset BACKEND_URL` in that terminal first.

Already cloned the branch? Pull updates only from a clean working tree; do not overwrite your own or Claude's uncommitted changes.

## How to use it

1. Start from the introduction and review the 20 sample people.
2. Fill in **Who I am**, **What I want**, and **What I can offer**.
3. Click **Rank 20 followers** to load the example ranking.
4. Review each person's score, mutual value, explanation, and three posts.
5. Edit the first DM, then choose **Send**, **Later**, or **Skip**.

| Action | What it does | What it does not do |
| --- | --- | --- |
| **Send** | Copies the draft and moves the person out of the active queue | It does not send a DM or call X |
| **Later** | Keeps the person and draft in a separate queue | It does not schedule a message |
| **Skip** | Moves the person to Skipped; you can move them back | It does not delete source data or block anyone |

The current Streamlit tab is labelled **Sent**, but it means **copied for manual sending**, not delivered. You still decide whether and where to send the message.

## Accounts and saved queues (Supabase)

Orbit requires sign-in. Supabase Auth handles email + password accounts, and Supabase Postgres stores each user's work:

| Table | Holds |
| --- | --- |
| `outreach_runs` | Each ranking: the profile you entered and the full ranked results |
| `outreach_items` | Your Send / Later / Skip decision and edited draft for each follower in a run |

Every write happens immediately. When you sign in again, Orbit reloads your latest queue with its statuses and drafts. Ranking again starts a new run, and older runs are kept.

Row-level security limits every row to its owner (`auth.uid() = user_id`). The `anon` role has no table access, and the app uses only the publishable key, never a secret key. The schema is in `supabase/migrations/20261210201500_saved_queues.sql`.

You can also set the two variables in `frontend/.streamlit/secrets.toml` instead of the environment. Without them, the app shows a configuration error in place of the sign-in form. For demos, turn off **Confirm email** in Supabase Auth settings; otherwise new accounts must confirm by email before they can sign in.

## Matching principles

Prioritise **what I can offer them**, not just what I want:

- Does their bio or a post name a concrete need I can address?
- Can they offer relevant experience, feedback, or knowledge in return?
- Is there specific evidence and an easy way to begin a conversation?

Do not award points just for being a VC, having a large audience, or holding a title. Do not invent expertise, shared interests, relationships, or credentials.

| Output | Meaning |
| --- | --- |
| `match_score` | A 0–100 outreach-priority heuristic, not a success probability |
| `Talk now` | Strong, concrete mutual value |
| `Nurture` | A plausible connection with a weaker immediate reason |
| `Skip` | No clear fit right now |

**Implementation:** demo mode uses fixed example scores. Optional live mode asks an LLM to assess the supplied evidence. There is no implemented fixed-weight formula or calibrated prediction.

### First-DM rules

1. Start from one specific detail in the person's supplied bio or posts.
2. Offer a small, concrete contribution when there is a genuine fit.
3. End with one low-effort question; avoid flattery or invented familiarity.
4. Write natural English and stay within **280 Unicode code points**.

All value-exchange text, explanations, DMs, and backend messages are in English. Each explanation must quote an actual excerpt from that same person's bio or posts. A valid quote proves the excerpt exists; it does not prove the model's interpretation is correct.

The backend checks generated DM length. The current Streamlit editor displays an over-limit warning but does not block copying an overlong manual edit, so keep edited drafts within the limit before copying. Combined emoji may contain more than one code point.

This MVP drafts **first DMs, not cold emails**.

## Demo data and project structure

```text
frontend/                    Current Streamlit product UI; maintained with Claude
  app.py                     Sign-in, profile form and outreach queue
  store.py                   Supabase auth and saved-queue reads/writes
  dm_box.py                  Editable DM and clipboard actions
  orbit_intro.py             Introduction
  data/
    my_profile.json          Editable example profile
    mock_profiles.json       20 fictional accounts, each with bio + three posts
    cached_results.json      English, hand-authored example results
  requirements.txt           Python dependencies
src/
  mock_profiles.json         Shared backend fixture
  cached_results.json        Same English example results
  lib/
    analysis.js              Default profile, prompt, validation, model requests
    analysis.test.js         Mocked-provider and HTTP tests
api.mjs                      /api/demo, /api/config, /api/analyze
server.mjs                   Node API and optional built React assets
supabase/migrations/         Saved-queue tables and row-level security
API_CONTRACT.md               Frontend/backend integration contract
.env.example                 Optional server configuration
```

The sample covers founders, VCs, students, creators, and unrelated accounts. `@NovaZhang0102` is the user's supplied handle; the default identity, goals, and offers are editable examples, not independently verified credentials.

There is no CSV upload, pasted-list import, or real follower import in this MVP. The repository also contains an earlier React prototype in `src/App.jsx`; the submission frontend is Streamlit. The React UI is not being edited in this pass.

## Optional live analysis

Skip this section for the demo. Live analysis needs an OpenAI or Anthropic API key with access to the selected model, and uses that provider's paid quota.

### 1. Start the backend

In a separate terminal, from the repository root:

```sh
npm ci
cp .env.example .env
```

Set `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` in your local `.env`, then run:

```sh
npm start
```

The backend listens on **http://localhost:3000** and reads the optional root `.env` file. Its API works without a React build. Visiting `/` without built assets returns an instruction to run `npm run build`; that does not prevent Streamlit from using the API.

### 2. Connect Streamlit

From `frontend/` with your Python environment active:

```sh
BACKEND_URL=http://localhost:3000 python -m streamlit run app.py
```

Optionally set `LLM_PROVIDER=openai` or `LLM_PROVIDER=anthropic`. Otherwise the frontend asks `/api/config` and chooses a configured provider, preferring OpenAI.

Clicking Rank now sends your profile and the batch of bios/posts to that provider. The backend makes **one provider request per batch**, without automatic retries. If live scoring fails, the Streamlit UI displays the error and explicitly falls back to cached examples for the sample profile.

### Keys and data

Never commit real keys, use a `VITE_` variable for secrets, or persist them in browser storage. Server-side keys are intended for trusted local use or an access-controlled deployment: this prototype has no authentication or quota limits. The backend does not log request bodies, provider responses, or credentials.

## API contract

The request and response shapes are unchanged. See [API_CONTRACT.md](API_CONTRACT.md) for the Streamlit integration.

| Endpoint | Purpose | Response |
| --- | --- | --- |
| `GET /api/demo` | Keyless example data | `{ profile, followers, results, mode: "demo", notice }` |
| `GET /api/config` | Credential availability, never secret values | `{ openaiConfigured, anthropicConfigured }` |
| `POST /api/analyze` | Analyze 1–20 people in one batch | `{ results, model, provider, mode: "live", generatedAt }` |

`profile` requires nonempty `identity`, `goals`, and `offers`, each at most 2,000 characters. Each follower needs a unique `@handle`, nonempty `bio`, and exactly three nonempty strings in `posts`. Optional display fields include name, role, category, location, and color.

```js
const response = await fetch('/api/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    profile: { identity, goals, offers },
    followers,
    provider: 'openai',       // or 'anthropic'
    apiKey,                   // optional when the server has a configured key
    model: 'gpt-4.1-mini',    // optional; Claude defaults to claude-sonnet-4-5
  }),
});
const data = await response.json();
if (!response.ok) throw new Error(data.error);
```

This JavaScript example assumes a same-origin client. The separate Streamlit app calls Node from Python; the backend does not enable browser cross-origin CORS.

Each result uses this schema:

```json
{
  "handle": "@alexbuilds",
  "match_score": 96,
  "i_can_offer": "Test the research workflow as a finance learner and send specific product notes.",
  "they_can_offer": "Experience building AI products and turning ideas into prototypes.",
  "reason": "Alex wants someone to “test our AI research tool on a real finance workflow”. Product testing from a finance learner's perspective directly addresses that need.",
  "first_dm": "Saw you're looking for finance workflow testers. I can try your research tool as a finance learner and share concrete feedback. Would a short test be useful?",
  "priority_tag": "Talk now"
}
```

This is an example, not a live model result. The backend checks that every input handle appears exactly once, scores are integers from 0 to 100, tags are valid, and DMs stay within 280 code points. Reasons must contain an exact 8–80-character source excerpt inside curly double quotation marks `“…”`.

Invalid inputs, provider failures, malformed JSON, and timeouts return `{ error }`. Do not relabel cached examples as live output or imply they reflect a newly edited profile.

## Verification and limitations

```sh
npm test
npm run build
```

- **Backend:** 10 tests cover fixture integrity, evidence quotes, Unicode DM limits, provider request contracts, HTTP errors, and missing built assets. Provider responses are mocked; no API charges.
- **Historical browser checks:** the earlier React prototype passed queue sorting, evidence, search, clipboard-only Send, Later/Skip/undo, and JSON export checks.
- **Not verified:** the current Streamlit UI end to end, its latest frontend changes, mobile behavior, and real OpenAI/Claude requests with a valid key.

Those historical React results do not establish the behavior of the current Streamlit frontend. Sign-in, saving and resume were checked with Streamlit AppTest against a stubbed Supabase client. There are no pre-commit hooks.

## Scope and roadmap

| In this MVP | Future work — not implemented |
| --- | --- |
| 20 fictional profiles and clearly labelled simulated results | X OAuth and consent-based follower import |
| Mutual value, source evidence, and first DMs | Matching from organiser-provided event rosters |
| Manual queue actions and clipboard copy | Cold-email drafts |
| Optional one-call LLM analysis | Real-user evaluation and matching-quality measurement |

No scraping, follower crawling, or automatic outreach. Orbit helps you decide what is worth saying; you decide whether to send it.
