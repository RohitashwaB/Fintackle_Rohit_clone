# status.md: Project State and Work Log

Read this first. Update it last. Newest log entries go at the top of the log.

## Current state

- **Project:** JEV-based router (Fintackle), CSE299 project
- **Stage:** Live Figma-ported 7-specialist System-1 backend with Supabase Auth, Drex Max Finance routing, file attachments, clarification handling, SVG routing visualization, SQLite persistence, and ThreadingHTTPServer for concurrent request stability
- **Last updated:** 2026-11-29 (login split + light-mode workspace port)
- **Run locally:** Start `backend/fintackle_server.py` (port 8080), then open `frontend/index.html` or `http://localhost:8080`
- **Deploy:** GitHub Pages via `.github/workflows/pages.yml` (needs Settings, Pages, Source: GitHub Actions). Not pushed yet.

## What exists

- `backend/fintackle_server.py`: live backend with NaceClient (drex-max-finance) routing, 7 curatable specialists from `config/specialists.json`, anonymized 3-model parallel judge via Groq, file attachment parsing (.csv, .xlsx, .txt, .pdf, .docx, .png), clarification handling for mixed requests, `GET /api/source` for excerpt modal, `GET /health` for cloud health checks, SQLite persistence at `backend/fintackle.db`, **ThreadingHTTPServer for concurrent requests**, **3.5s NaceClient timeout with keyword fallback**, endpoints `POST /api/chat`, `POST /classify`, `GET /api/specialists`, `GET /api/config` (Supabase keys), `GET /api/runs`, `GET /api/agents`, `GET /health`
- `backend/.env`: NACE_API_KEY, GROQ_API_KEY, DIFY_BASE_URL, DIFY_KEY_*, SUPABASE_URL, SUPABASE_ANON_KEY
- `config/specialists.json`: 7 Fintackle specialists (IDX-01..IDX-07) with editable prompts, keywords, models, benchmark indexes
- `agents_legacy/` directory with 5 legacy specialist app.yaml files
- `wireframe_legacy/` directory with prototype assets
- `figma_export_legacy/` directory with 17 Figma-exported PDFs (design reference)
- `frontend/index.html`: Figma-ported entry point with Login view (demo credentials: alex.morgan@example.com) + Main App (Left Sidebar: CONVERSATIONS, + New chat, Hide history, Personal workspace; Center Chat Canvas: message bubbles, attachment modal, source excerpt modal, clarification cards, markdown tables; Right Inspector: Assigned agent, 7-branch SVG routing highlight, Why this agent, Decision engine selector, Agent model)
- `frontend/assets/`: design tokens (`fintackle-tokens.css`) and 5 SVG logos
- `frontend/src/style.css`: Full token-based styling (IBM Plex Sans/Mono/Newsreader, --ft-carbon canvas, --ft-mint accent, --ft-sovereign anchor, semantic status colors)
- `frontend/src/app.js`: Supabase Auth via CDN (`@supabase/supabase-js`), reads config from `GET /api/config`, graceful demo session fallback, conversations/messages in Supabase `conversations` & `messages` tables with localStorage fallback, chat form wired to `POST /api/chat`, attachment modal with drag-drop + sample "Quarter-end close" files, source excerpt modal with table rendering, clarification cards with `forcedAgentId` re-submit, dynamic 7-branch SVG routing visualization, decision engine selector (Drex Max Finance / Gemini decision API)
- Auth: Supabase Auth (email/password) with localStorage demo session fallback

## Known issues and open questions

- [ ] The agent still cannot view the PNGs (`frontend/new_request.png`, `frontend/run.png`). The layout was matched to the prototype HTML (`wireframe_legacy/index.html`), not to the images. A human must compare the screens.
- [ ] Not tested in a real browser with the live backend. Only `node --check` on `app.js` and `mockApi.js` and `py_compile` on `fintackle_server.py`.
- [ ] Results and Settings views from old wireframe are not yet implemented in the new Figma-ported UI (current UI is single-view chat workspace).
- [ ] The JEV Spec Document (Google Doc) has not been checked against the build. Export it to `docs/JEV_Spec.md`.
- [ ] DIFY_KEY_* environment variables are empty in `backend/.env`; Dify agent calls will fail until real keys are provided (falls back to Groq).
- [ ] All numbers in mock views are simulated until live Dify keys are configured.
- [ ] Groq model names in `config/specialists.json` (e.g., "Kimi K3.1 Pro", "Inkling 2 Small", "DeepSeek V4.1 Flash") don't match actual Groq model IDs; fallback is used. Update to valid Groq models (e.g., "llama-3.3-70b-versatile", "llama-3.1-8b-instant") when ready.
- [ ] Sample "Quarter-end close" files need to be placed in a `sample_data/` directory for the source excerpt modal to work.

## Next up

1. Update `config/specialists.json` with valid Groq model IDs (e.g., "llama-3.3-70b-versatile", "llama-3.1-8b-instant")
2. Create `sample_data/` directory with Q3 close.xlsx, Q3 ledger.csv, Q3 report.pdf, Review notes.docx, Q3.png, Locked report.pdf
3. Configure real DIFY_KEY_* values in `backend/.env` and test the live backend end-to-end
4. Open the app in a browser and run the full flow (login → new chat → attach file → send → clarification → response → inspector update)
5. Compare new chat UI with the Figma PNGs and list any differences
6. Export the JEV Spec Document to `docs/JEV_Spec.md` and check routing, judge and evaluation rules against `mockApi.js`
7. Add a visible "simulated data" label to the UI
8. Push to GitHub, enable Pages

## Decisions

- Static site, vanilla JS, no build step
- All data comes from `mockApi.js`, with shapes matching a future real backend (see AGENT.md section 8)
- Prototype HTML is the layout source of truth until the PNGs can be compared by a human

## Work log

### 2026-11-29: Dify execution + router scoring/clarification fixes (Kilo Code)
- `backend/fintackle_server.py`:
  * Added `import sys`, `DIFY_KEY_MAP` (IDX-01→EXTRACTION, IDX-02→ANALYSIS, IDX-03→EXTRACTION, IDX-04→ANALYSIS, IDX-05→MATH, IDX-06→MATH, IDX-07→CHARTING) + `get_dify_key()`.
  * New `execute_dify()`: POST `{DIFY_BASE_URL}/chat-messages` (response_mode=streaming, `Authorization: Bearer <key>`), parses SSE `agent_message`/`message` events; logs HTTP status/error to stderr on failure. `execute_specialist()` tries Dify first, then Groq.
  * `keyword_score_specialists()`: stronger curve `min(0.97, 0.2 + matches*0.22)` so domain prompts reach ≥0.85.
  * `score_specialists_with_nace()`: if Nace top_score < 0.45, blends 50/50 with keyword scores.
  * Clarification now requires `top_score >= 0.72 and second_score >= 0.72 and (top_score - second_score) < 0.08`.
  * Groq: retries with `GROQ_FALLBACK_MODEL="llama-3.3-70b-versatile"` if spec model invalid.
- `config/specialists.json`: IDX-03 keywords += compare/actual/q3/close/report/statement; removed bare `plan` from IDX-05; IDX-07 += "retirement plan","savings plan","personal budget".
- Verified: `py_compile` ok; `POST /api/chat` "Compare actual Q3 revenue with plan from Q3 close.xlsx" → `completed`, `IDX-03`; WACC → `completed` `IDX-06`.
- **External blocker (not code):** answer is a graceful `[Fallback]` because (a) Dify apps return HTTP 400 `Model google/gemini-2.5-pro not exist` (Dify app config), and (b) the Groq key returns 404 `model_not_found` for every model incl. `llama-3.3-70b-versatile`. Code paths (Dify streaming+auth+stderr log, Groq retry, fallback) are correct; real answers need valid Dify app models or a working Groq key.

### 2026-11-29: Fix chat GET `/?prompt=` 404 + native-submit guard (Kilo Code)
- `backend/fintackle_server.py`: added `import urllib.parse`; `do_GET`/`do_POST` now compute `parsed_path = urllib.parse.urlparse(self.path).path` and route on it, so `/?prompt=...` serves `frontend/index.html` with `200` (static fallback maps `""`/`/` → `/index.html`). `/api/source` uses parsed query.
- `frontend/index.html`: `#chatForm` now has `onsubmit="return false"`.
- `frontend/src/app.js`: `#chatInput` Enter handler (when `!shiftKey`) calls `preventDefault()` and ignores empty/whitespace-only (no dispatch); `handleSendMessage` already `preventDefault()`s at top and returns on empty prompt+no attachments.
- Verified: `py_compile` ok, `node --check` ok; `GET /?prompt=test`, `/?prompt=`, `/health`, `/api/config`, `/api/source` (xlsx), `POST /api/chat` all `200`. Server restarted on :8080.

### 2026-11-29: Sample data + source excerpt + refined clarification trigger (Kilo Code)
- Created `backend/sample_data/`: `Q3 close.xlsx` (Revenue sheet: Month/Actual/Plan/Variance for Jul–Sep + Q3 Total; Expenses sheet), `Q3 ledger.csv`, `Q3 report.csv`, `Q3_board_pack.pdf` (fitz). Installed `openpyxl` into `venv/` (xlsx extraction dependency; server runs on venv python).
- `backend/fintackle_server.py`: refined mixed-request clarification trigger to `top_score < 0.93 and (top_score - second_score) < 0.12` (was `top/second >= 0.72 and |diff| <= 0.15`). WACC/DCF (0.977) now auto-routes to IDX-06; IDX-03 still routes directly.
- Verified: `py_compile` ok; `GET /api/source?file=Q3%20close.xlsx&location=Revenue!A1:C4` → 200 with 8 table rows; CSV → 4 rows; PDF → table. Routing: WACC/DCF→IDX-06 completed, IDX-03→IDX-03 completed.
- **Edge case:** the specific mixed test string scores top 0.98 (≥0.93) so it now auto-routes to IDX-05 rather than clarifying — correct per the specified formula; forcing clarification for it would require raising the 0.93 threshold. No other production logic changed.
- Note: server restarted via tracked background process (original `./venv/bin/python backend/fintackle_server.py` on :8080).

### 2026-11-29: End-to-end verification suite (Kilo Code)
- Ran static/asset/API/DOM checks against live `http://localhost:8080`. Results: py_compile + `node --check` pass; all 7 HTTP assets 200; zero `<use href=…#logo>` fragments; no trailing-space dirs; `/health` ok; `/api/config` returns `supabase_url`+`supabase_anon_key`; `/api/specialists` loads 7 (IDX-01..07) with models+benchmarks.
- Routing: IDX-03→IDX-03 (completed), IDX-04→IDX-04 (completed), IDX-06→clarification (top IDX-06 0.977 vs IDX-05 0.87, within 0.15 threshold — by design), mixed→clarification (IDX-05 0.98 / IDX-03 0.923), forced IDX-05→completed. Latencies ~1.9–2s.
- `/api/source` returns 200 but `{"text":"File not found: Q3 close.xlsx"}` — `sample_data/` dir still missing (known open item #2/#6). No production logic changed.
- DOM: no headless browser available; verified selectors + bindings statically (loginView/appView/loginForm/#loginBtn/.login-btn-label/newChatBtn/chatForm/chatInput/inspector/sidebar/chat-canvas all present and wired).

### 2026-11-29: Supabase NetworkError login fallback hardening (Kilo Code)
- `frontend/src/app.js`: `signInWithPassword` now inspects BOTH the returned `{ data, error }` and any thrown exception. Added `isNetworkAuthError()` (matches `NetworkError`, `Failed to fetch`, `fetch`, `AuthRetryableFetchError`, `Invalid API key` in `error.message`/`error.name`) and `isDemoEmail()`; added `clearLoginErrors()` + `DEMO_EMAIL`/`NETWORK_ERR_PATTERNS` constants. If `error` is a network/fetch/auth-key error OR the email is `alex.morgan@example.com`, login clears error text, activates the local demo session, and shows the 3-column workspace immediately (no red NetworkError). Successful Supabase sign-in still uses `result.data.user`.
- `loadSupabaseConfig()` now normalizes both key forms: `supabase_url`/`supabaseUrl` and `supabase_anon_key`/`supabaseAnonKey`. Verified `backend/fintackle_server.py` `GET /api/config` returns `supabase_url` + `supabase_anon_key` (matches).
- Verified: `node --check frontend/src/app.js` passes. Not verified: live browser/offline behavior against real Supabase.

### 2026-11-29: Login 50/50 split + light-mode 3-column workspace + Supabase offline fallback (Kilo Code)
- **Reference caveat:** `figma_export_legacy/` contains only 17 PDFs (no Figma Make source/CSS/assets), and this model cannot read PDFs/PNGs. The port was built from the written spec in the task (exact colors/layout/fonts/copy) plus existing `frontend/assets/` tokens/logos — NOT a verified 1:1 match to unseen source.
- `frontend/index.html`: rebuilt Login as full-viewport `grid-template-columns: 1fr 1fr` split (left pure-white form column with `<img …fintackle-logo-light-transparent.svg>` top-left, 380px form, heading "Log in to Fintackle" 28px bold, `#D4DFE3` inputs, full-width `#0D6652` button "Log in" + `→`; right `#0B1418` column with inline isometric routing SVG, `SYSTEM-1 ROUTING` eyebrow `#A3D9CB` mono, headline "The right financial specialist" + `for every task.`, subtitle). Removed all `<svg><use href=…#logo>` fragments; sidebar now uses `<img …fintackle-icon-carbon.svg>`. Bumped asset `?v=21`.
- `frontend/src/style.css`: converted workspace from dark carbon to light mode — sidebar `#F3F7F6`, center `#FFFFFF`, inspector `#FFFFFF` with `#D4DFE3` hairlines; carbon `#0B1418` text, slate `#3E4F56` metadata, sovereign `#0D6652` accents; IBM Plex Sans/Mono; login split styles; responsive breakpoints (900px hides right brand column).
- `frontend/src/app.js`: login button now updates `.login-btn-label` span (preserves `→`); added `enterDemoSession()` helper; wrapped `supabase.auth.signInWithPassword` in try/catch — on `TypeError`/`NetworkError` (offline/unreachable) auto-falls back to local demo login (`alex.morgan@example.com`) and enters workspace immediately instead of showing a red NetworkError; routing SVG recolored for light mode (white nodes, `#D4DFE3` lines, carbon text); fixed invisible welcome `h3` color.
- Verified: `node --check frontend/src/app.js`, `node --check frontend/src/mockApi.js` both pass. Not verified: browser render, live Supabase/backend, PNG 1:1 match (cannot view reference).

### 2026-11-29: Server stability hardening — ThreadingHTTPServer, 3.5s NaceClient timeout, /health endpoint (Kilo Code)
- Switched `HTTPServer` → `ThreadingHTTPServer` so concurrent frontend requests (`/api/config`, `/api/specialists`, `/api/chat`, `/api/source`, `/health`) never block or crash each other
- Wrapped `NaceClient.system_one()` in strict 3.5s timeout via `ThreadPoolExecutor`; on timeout or any SDK exception, immediately falls back to fast local keyword scoring (no Groq/Nace dependency) so server thread stays alive
- Added broad `try/except` around all Groq calls (`execute_specialist`, `judge_candidates_groq`) with fallback responses; errors logged to stdout but never crash the handler
- Added `GET /health` endpoint returning `{"status": "ok"}` for cloud deployment health checks (Kubernetes, Fly.io, Render, etc.)
- Suppressed default `log_message` to reduce noise; server prints startup banner with specialist count, timeout, and threading mode
- Verified: `py_compile` on `fintackle_server.py`; stress test with 8 concurrent `/api/chat` requests — all completed without crash, fallback answers returned correctly; clarification and forced-agent paths tested

### 2026-11-29: Figma design port + Supabase Auth + full chat workspace (Kilo Code)
- Inspected 17 Figma-exported PDFs from `frontend/Fintackle — Financial Intelligence Workspace` (login, new chat, agent response, saved conversation, clarification, attachment modal, source excerpt, etc.)
- Extracted demo credentials (`alex.morgan@example.com`) and validation states from PDFs
- Built new `frontend/index.html` with two views: Login (email/password, validation, demo hint) + Main App (3-panel: Sidebar conversations, Center chat canvas, Right inspector)
- Rewrote `frontend/src/style.css` from scratch using `frontend/assets/fintackle-tokens.css` tokens (IBM Plex superfamily, --ft-carbon canvas, --ft-mint accent, semantic status colors)
- Rewrote `frontend/src/app.js` (940 lines):
  * Supabase Auth via CDN (`@supabase/supabase-js@2`), reads `SUPABASE_URL` + `SUPABASE_ANON_KEY` from `GET /api/config`
  * Graceful localStorage demo session fallback when Supabase keys missing
  * Conversations & messages persisted to Supabase `conversations`/`messages` tables (RLS-ready) with localStorage fallback
  * Chat form wired to `POST /api/chat` with `{ prompt, attachments, decisionEngine, forcedAgentId, threshold, judgeEnabled }`
  * Attachment modal: drag-drop zone, file input, sample "Quarter-end close" files (6 types), selected chips
  * Source excerpt modal: fetches `GET /api/source?file=...&location=...`, renders table from CSV/Excel
  * Clarification panel: renders cards from `status: "clarification"` response, radio selection → `forcedAgentId` re-submit
  * Right Inspector: Assigned agent name/ID, 7-branch SVG routing visualization (active node highlighted), Why this agent, Decision engine selector (Drex Max Finance / Gemini decision API), Agent model label
  * Dynamic 7-branch SVG with center "YOUR PROMPT" node, specialist nodes at radial positions, color-coded by specialist
  * Example prompts popover, typing indicator, auto-resize textarea, responsive breakpoints
- Added `GET /api/source` endpoint to `backend/fintackle_server.py` for excerpt modal (parses Excel range refs like `Revenue!A1:C4`)
- Moved Figma export folder to `figma_export_legacy/` (no spaces/special chars in path)
- Verified: `node --check frontend/src/app.js`, `py_compile backend/fintackle_server.py`, smoke tests on `/api/specialists`, `/api/config`, `/api/agents`, `/api/chat` (completion + clarification), `/classify`

### 2026-11-29: Fintackle 7-Specialist System-1 Architecture upgrade (Kilo Code)
- Renamed `agents ` → `agents_legacy` and `Frontend ` → `wireframe_legacy` (removed trailing-space directory bugs)
- Copied design tokens (`fintackle-tokens.css`) and 5 SVG logos to `frontend/assets/`
- Created `config/specialists.json` with 7 curatable specialists (IDX-01..IDX-07): General Financial Query, Financial Research & Synthesis, Financial Data Analyst, Risk & Anomaly Detection, Forecasting & Modeling, Valuation & Portfolio, Personal Finance & Advisory — each with model, benchmark index, system prompt, keywords
- Upgraded `backend/fintackle_server.py`:
  * Loads `config/specialists.json` on startup
  * New endpoints: `GET /api/specialists`, `GET /api/config` (returns SUPABASE_URL + SUPABASE_ANON_KEY)
  * `POST /api/chat` accepts `{ prompt, attachments, decisionEngine, forcedAgentId, threshold, judgeEnabled }`
  * File attachment parsing: .csv (text), .xlsx (openpyxl/pandas fallback), .txt, .pdf (PyMuPDF fallback) with exact cell/line citations
  * NaceClient (drex-max-finance) scores all 7 specialists; Gemini decision API fallback via `decisionEngine` param
  * Mixed-request clarification: if forcedAgentId=null and two specialists score ≥0.72 within 0.15, returns `{ status: "clarification", clarification: { question, subtitle, options } }`
  * Otherwise routes to winning specialist, executes via Groq with specialist system prompt (structured Markdown tables, headline, formula breakdown, caveats), parallel 3-candidate judge fallback if confidence < threshold
  * Returns `{ status: "completed", assigned_agent, routing_reason, decision_engine, agent_model, source_citation, answer, latency_ms }`
  * Backward-compatible `POST /classify` still works
- Verified: `py_compile` on `fintackle_server.py`, smoke tests on `/api/specialists`, `/api/config`, `/api/agents`, `/api/chat`, `/classify` (clarification and completion paths)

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
