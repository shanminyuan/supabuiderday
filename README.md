# Orbit · Follower Outreach Queue

输入「我是谁、想要什么、能提供什么」和 20 个 mock follower profiles，得到按优先级排序的双向价值与 first DM。账号与帖子均为虚构；示例结果为人工编写，并非真实 LLM 输出。

## Run

Node.js 22+ (this project was verified with Node 24).

```sh
npm ci
npm run dev                 # development, http://localhost:5173
npm test                    # native Node tests; no external API charges
npm run build
npm start                   # production, http://localhost:3000
```

There are no pre-commit hooks. No login, database, X API or automatic messages.

## Claude UI integration contract

The UI is React. The Vite development server and production Node server expose the same same-origin API; do not put an API key in a `VITE_` variable or commit one.

### `GET /api/demo`

Returns `{ profile, followers, results, mode: "demo", notice }`. `profile` has `name`, `handle`, `identity`, `goals`, `offers`. Each follower has `handle`, `name`, `role`, `category`, `location`, `color`, `bio`, and `posts` (exactly three strings). Results are sorted by score and validated against the profiles. Display a visible **预置示例 · 非实时 AI 分析** label.

Static data is available at `src/mock_profiles.json` (20 people) and `src/cached_results.json` (20 output examples). They are fixtures; do not claim these are Nova's actual followers. Only the user's supplied handle `@NovaZhang0102` is confirmed. The default identity, goals and offers are editable demonstration text.

### `POST /api/analyze`

Content-Type must be `application/json`. One request makes **exactly one** provider call for the whole batch. There are no automatic retries or silent switches to demo mode.

```js
const response = await fetch('/api/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    profile: { name, handle, identity, goals, offers },
    followers,                    // 1–20; unique handles, bio + 3 posts
    provider: 'openai',            // or 'anthropic'
    apiKey,                        // React memory only; clear after the request
    model: 'gpt-4.1-mini',         // optional; Claude default: claude-sonnet-4-5
  }),
});
const data = await response.json();
if (!response.ok) throw new Error(data.error);
// data = { results, model, provider, mode: 'live', generatedAt }
```

Every result follows the requested schema:

```json
{
  "handle": "@alexbuilds",
  "match_score": 96,
  "i_can_offer": "...",
  "they_can_offer": "...",
  "reason": "Includes a verifiable direct quote from a supplied bio or post.",
  "first_dm": "An English DM of at most 280 Unicode characters, ending with a low-effort ask.",
  "priority_tag": "Talk now"
}
```

`priority_tag` is `Talk now | Nurture | Skip`. Scores are prioritisation heuristics, not probabilities. The server rejects unknown/duplicate/missing handles, invalid scores or tags, oversized DMs, and reasons without a verbatim 8–80-character quote from that same person's supplied text. It returns `{ error }` on invalid input, provider failure, malformed JSON or timeout. Keep the previous queue visible on error and offer an explicit demo fallback.

### `GET /api/config`

Returns `{openaiConfigured, anthropicConfigured}` booleans, never secrets. Optionally run the server with `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`; `npm start` also reads an optional `.env` file. Server-side keys are for trusted local use or a deployment behind access control, not a public unauthenticated endpoint. The server doesn't log request bodies, provider responses or keys. Keys entered in the UI should never enter local/session storage. Profile and follower data are sent to the chosen provider only when the user clicks Generate.

## Queue semantics

- **Send**: copy the editable DM and mark **Ready to send**, not **Sent**. No X API call or auto-send.
- **Later**: move the person to a separate later queue, preserving their analysis.
- **Skip**: remove the person from the active queue; support undo.
- Show the specific quoted reason, both sides of the value exchange, all three original posts, and a live 280-character counter.
- Demo cache is tied to its example profile. Editing a profile requires live regeneration; never imply cached results reflect new inputs.

## Verification status

Nine backend/fixture tests pass with mocked provider responses. Real OpenAI/Claude requests require a valid user API key and have not yet been exercised. The included cache is a labelled, hand-authored backup, not a saved successful model call.

## Roadmap

X OAuth and consent-based follower import; organiser-provided event rosters; email outreach drafts. No scraping, follower crawling, or automatic outreach in the MVP.
