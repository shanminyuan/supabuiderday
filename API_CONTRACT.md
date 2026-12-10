# Orbit: frontend and backend contract

The UI is the Streamlit app in `frontend/`. The backend is the Node server (`server.mjs`, `api.mjs`,
`src/lib/analysis.js`). Please do not build a second UI, and tell the other side before changing this API.

## Run

Backend, on port 3000. Needs Node 22+ and `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` in the environment.
Never commit a key: this repository is public.

```bash
node server.mjs
```

Frontend, on port 8501:

```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

By default the frontend is a demo: it shows simulated scores and never calls the backend. For live scoring,
set `BACKEND_URL=http://localhost:3000` before starting it. It also reads an optional `LLM_PROVIDER` (`openai` or `anthropic`). Without it, the frontend asks `GET /api/config` which key is set
and prefers OpenAI.

## POST /api/analyze

Request, with 1 to 20 followers and exactly 3 posts each:

```json
{
  "provider": "openai",
  "profile": {"identity": "who I am", "goals": "what I want", "offers": "what I can give"},
  "followers": [{"handle": "@xxx", "name": "...", "bio": "...", "posts": ["...", "...", "..."]}]
}
```

Response `200`, with one result per follower:

```json
{
  "results": [
    {
      "handle": "@xxx",
      "match_score": 87,
      "i_can_offer": "...",
      "they_can_offer": "...",
      "reason": "quotes a post or the bio",
      "first_dm": "280 characters or fewer",
      "priority_tag": "Talk now | Nurture | Skip"
    }
  ]
}
```

Any other status returns `{"error": "readable message"}`. The frontend shows that message and falls back to
`frontend/data/cached_results.json`. It waits up to 120 seconds.

## Sample data

`frontend/data/mock_profiles.json` is `src/mock_profiles.json` plus two contact fields the frontend uses:
`email` (demo addresses on example.com) and `x_url` (empty for the fictional accounts). `frontend/data/cached_results.json` is the
English version of `src/cached_results.json`.

## Language

The Streamlit UI, shared demo results, default profile, live-analysis prompt, and backend error messages use English.
The earlier React prototype is not the submission frontend and has not been edited in this pass.
