# status.md: Project State and Work Log

Read this first. Update it last. Newest log entries go at the top of the log.

## Current state

- **Project:** JEV-based router (Fintackle), CSE299 project
- **Stage:** Live multi-agent router backend with Dify specialist agents, SQLite persistence, and Drex Max Finance routing (no auth)
- **Last updated:** 2026-11-23
- **Run locally:** Start `backend/fintackle_server.py` (port 8080), then open `frontend/index.html` or `http://localhost:8080`
- **Deploy:** GitHub Pages via `.github/workflows/pages.yml` (needs Settings, Pages, Source: GitHub Actions). Not pushed yet.

## What exists

- `backend/fintackle_server.py`: live backend with NaceClient (drex-max-finance) routing, Dify specialist agent integration, anonymized 3-model parallel judge via Groq, SQLite persistence at `backend/fintackle.db`, no authentication, endpoints `POST /classify`, `GET /api/runs`, `GET /api/agents`
- `backend/.env`: NACE_API_KEY, GROQ_API_KEY, DIFY_BASE_URL, DIFY_KEY_EXTRACTION/MATH/CODING/ANALYSIS/CHARTING
- `agents /` directory with 5 specialist app.yaml files (Fintackle-Analyst, Fintackle-Charter, Fintackle-Coder, Fintackle-Quant, FINTACLE- extractor )
- `frontend/index.html`: fixed entry point, wireframe-style shell with 4 tabs, no sign-in overlay, no auth UI
- Auth: none (all endpoints open, no session gating)
- New request: prompt box, threshold dropdown, 3 example prompts, Run, recent runs loaded from backend API
- Run: stepwise sub-task table, parallel panel (Candidates A/B/C, judge ranks, sandbox), fallback notice, benchmark bars by category, cost log with % saved vs a frontier model, verified answer (rendered with markdown), Download log (JSON), Replay
- Results: past runs from backend API plus SVG comparison of JEV routing vs best single model vs random routing
- Settings: default threshold, judge on/off, model and benchmark table the router reads
- `src/mockApi.js` is the mock data producer: `getConfig()`, `decomposePrompt()`, `aggregateComparisons()` (fixed syntax error)
- Data files in `src/data/` (benchmarks, models, examples)

## Known issues and open questions

- [ ] The agent still cannot view the PNGs (`frontend/new_request.png`, `frontend/run.png`). The layout was matched to the prototype HTML (`Frontend /wireFrame_assets/index.html`), not to the images. A human must compare the screens.
- [ ] Not tested in a real browser with the live backend. Only `node --check` on `app.js` and `mockApi.js` and `py_compile` on `fintackle_server.py`.
- [ ] Folder naming: `Frontend /wireFrame_assets` and `agents ` (trailing space) have trailing spaces and mixed case. Rename later because it can break paths on GitHub and Linux.
- [ ] Results and Settings have no wireframe. They were built to match the style.
- [ ] The JEV Spec Document (Google Doc) has not been checked against the build. Export it to `docs/JEV_Spec.md`.
- [ ] DIFY_KEY_* environment variables are empty in `backend/.env`; Dify agent calls will fail until real keys are provided (falls back to Groq).
- [ ] All numbers in mock views are simulated until live Dify keys are configured.

## Next up

1. Configure real DIFY_KEY_* values in `backend/.env` and test the live backend end-to-end
2. Open the app in a browser and run the full flow (example, Run, parallel, fallback, cost, log, replay, Results, Settings, refresh persistence)
3. Compare Run and New request with the two PNGs and list any differences for the agent
4. Export the JEV Spec Document to `docs/JEV_Spec.md` and check routing, judge and evaluation rules against `mockApi.js`
5. Add a visible "simulated data" label to the UI
6. Rename the wireframe and agents folders, update paths, push to GitHub, enable Pages

## Decisions

- Static site, vanilla JS, no build step
- All data comes from `mockApi.js`, with shapes matching a future real backend (see AGENT.md section 8)
- Prototype HTML is the layout source of truth until the PNGs can be compared by a human

## Work log

### 2026-11-23: Removed all Google auth and session gating (Kilo Code)
- Removed Google OAuth imports, `/api/auth/config`, `/api/me`, `/auth/google`, `/auth/logout` routes from `backend/fintackle_server.py`
- Removed `_require_auth`, `get_or_create_user`, `get_user_by_id`, `get_current_user`, `set_session_cookie`, `clear_session_cookie` helpers
- Removed `users` table creation; `runs` table keeps `user_id` column but defaults to `"default"`
- Removed auth checks on `POST /classify` and `GET /api/runs`
- Removed GSI script tag, `#signInOverlay`, `#authNav`, user chip, sign-out button from `frontend/index.html`
- Removed `checkAuth`, `updateAuthUI`, `handleSignIn`, `handleSignOut`, `initGSI`, `waitForGSI`, `showGsiError` from `frontend/src/app.js`
- Removed all auth CSS (`.auth-nav`, `.sign-in-overlay`, `.google-btn`, `.gsi-button-container`, `.fallback-btn`, `.localhost-notice`, etc.) from `frontend/src/style.css`
- Verified: `py_compile` on `fintackle_server.py`, `node --check` on `app.js` and `mockApi.js`

### 2026-11-23: Gmail-only Google Identity auth + user-scoped history (Kilo Code)
- Added `users` table and `user_id` column migration on `runs` table in `backend/fintackle.db`
- Added auth endpoints: `GET /api/auth/config`, `POST /auth/google`, `GET /api/me`, `POST /auth/logout`
- `POST /auth/google` verifies Google ID token via `google-auth`, enforces `email_verified` and `@gmail.com` domain, upserts user, sets HttpOnly `fintackle_session` cookie
- `POST /classify` and `GET /api/runs` scoped to authenticated user's `user_id`
- `frontend/index.html`: loads GSI client script, sign-in overlay, nav user chip + sign-out button
- `frontend/src/app.js`: auth state management (`checkAuth`, `handleSignIn`, `handleSignOut`), GSI callback integration, UI gating until authenticated
- Added `GOOGLE_CLIENT_ID` to `backend/.env`
- Verified: `py_compile` on `fintackle_server.py`, `node --check` on `app.js`

### 2026-11-23: Live multi-agent router backend (Kilo Code)
- Rewrote `backend/fintackle_server.py` with agent registry from `agents/*/app.yaml`, Dify streaming client, real routing with parallel execution and anonymized judge via Groq, SQLite persistence at `backend/fintackle.db`, endpoints `POST /classify`, `GET /api/runs`, `GET /api/agents`
- Added `DIFY_BASE_URL` and `DIFY_KEY_*` variables to `backend/.env`
- Fixed `frontend/src/mockApi.js` duplicated array syntax error (`quality: [94, 89, 74] [94, 89, 74]`)
- Updated `frontend/src/app.js`: sends `{ prompt, threshold, judgeEnabled }` to `/classify`, loads history from `/api/runs`, renders `verified_answer` with `formatMarkdown()`, fixed `top3[0].name` Judge winner bug
- Verified: `py_compile` on `fintackle_server.py`, `node --check` on `app.js` and `mockApi.js`

### 2026-11-09: Rebuild to match wireframe prototype (Kilo Code)
- Rebuilt `index.html`, `style.css`, `app.js`, `mockApi.js` to follow the prototype structure (nav, sub-task table, parallel path, fallback notice, benchmark bars, cost log, verified answer, download and replay)
- Kept the data contract and the four-function API; data files unchanged
- Verified: `node --check` on both JS files, Node smoke test (config, 4 sub-task mixed run, parallel path, totals and savings)
- Not verified: browser run, PNG match

### 2026-11-09: Initial multi-file frontend (Kilo Code)
- Split the single-file prototype into `index.html`, `src/style.css`, `src/app.js`, `src/mockApi.js`, `src/data/*`
- Added `README.md`, `.github/workflows/pages.yml`, updated `.gitignore`
- Verified: `node --check`, Node smoke test of `mockApi.runRequest`
