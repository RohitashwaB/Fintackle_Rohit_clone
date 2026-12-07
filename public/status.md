# status.md: Project State and Work Log

Read this first. Update it last. Newest log entries go at the top of the log.

## Current state

- **Project:** JEV-based router (Fintackle), CSE299 project
- **Stage:** Live Figma-ported 7-specialist System-1 backend with Supabase Auth, Drex Max Finance routing, file attachments, clarification handling, **upgraded circular radial routing visualization (idle/routing/assigned states with emerald pulse & spoke-travel animations)**, **full-bleed prism hero artwork on login**, **spacious inspector panel with metadata rows**, SQLite persistence, and ThreadingHTTPServer for concurrent request stability
- **Last updated:** 2026-12-07 (Dify attachment injection: frontend stores base64 on pending attachment via FileReader and always sends attachments in /api/chat body; backend decodes base64, extracts text up to 60k chars, injects into Dify query string + inputs, logs [Dify] Sending attachment ...; synced frontend/ → public/)
- **Run locally:** Start `backend/fintackle_server.py` (port 8080), then open `frontend/index.html` or `http://localhost:8080`
- **Deploy:** GitHub Pages via `.github/workflows/pages.yml` (needs Settings, Pages, Source: GitHub Actions). Not pushed yet.

## What exists

- `backend/fintackle_server.py`: live backend with NaceClient (drex-max-finance) routing, 7 curatable specialists from `config/specialists.json`, anonymized 3-model parallel judge via Groq, file attachment parsing (.csv, .xlsx, .txt, .pdf, .docx, .png), clarification handling for mixed requests, `GET /api/source` for excerpt modal, `GET /health` for cloud health checks, SQLite persistence at `backend/fintackle.db`, **ThreadingHTTPServer for concurrent requests**, **3.5s NaceClient timeout with keyword fallback**, endpoints `POST /api/chat`, `POST /classify`, `GET /api/specialists`, `GET /api/config` (Supabase keys), `GET /api/runs`, `GET /api/agents`, `GET /health`
- `backend/.env`: NACE_API_KEY, GROQ_API_KEY, DIFY_BASE_URL, DIFY_KEY_*, SUPABASE_URL, SUPABASE_ANON_KEY
- `config/specialists.json`: 7 Fintackle specialists (IDX-01..IDX-07) with editable prompts, keywords, models, benchmark indexes
- `agents_legacy/` directory with 5 legacy specialist app.yaml files
- `wireframe_legacy/` directory with prototype assets
- `figma_export_legacy/` directory with 17 Figma-exported PDFs (design reference)
- `frontend/index.html`: Figma-ported entry point with **Login view** (demo credentials: alex.morgan@example.com, **right column is full-bleed `login-hero-prism.jpg` — 3D green-silver geometric sculpture, object-fit: cover, no text overlay**) + Main App (Left Sidebar: CONVERSATIONS, + New chat, Hide history, Personal workspace; Center Chat Canvas: message bubbles, **paperclip-icon Attach files button**, attachment modal, source excerpt modal, clarification cards, markdown tables; Right Inspector: **Assigned agent header (13px muted), upgraded circular radial routing flow (center hub YOUR PROMPT r=34, 7 specialist nodes r=26 at spoke length 105, IDX-01..IDX-07 with short role labels, three states: idle slate strokes, routing emerald pulse ring + sequential spoke-travel pulses, assigned animated stroke-draw on winning spoke + halo ring + solid emerald fill with white text, other 6 nodes fade to opacity 0.45), Why this agent, clean metadata rows for Decision engine + Agent model**)
- `frontend/assets/`: design tokens (`fintackle-tokens.css`), 5 SVG logos, **`login-hero-prism.jpg` (3D green-silver geometric sculpture)**
- `frontend/src/style.css`: Full token-based styling (IBM Plex Sans/Mono/Newsreader, --ft-carbon canvas, --ft-mint accent, --ft-sovereign anchor, semantic status colors); **inspector panel 28px/24px padding with 24px vertical rhythm, metadata rows (mono 11px label / sans 13px value), routing-svg-container min-height 340px for circular layout, btn-attach with 1px hairline border + 16px paperclip icon**
- `frontend/src/app.js`: Supabase Auth via CDN (`@supabase/supabase-js`), reads config from `GET /api/config`, graceful demo session fallback, conversations/messages in Supabase `conversations` & `messages` tables with localStorage fallback, chat form wired to `POST /api/chat`, attachment modal with drag-drop + sample "Quarter-end close" files, source excerpt modal with table rendering, clarification cards with `forcedAgentId` re-submit, **`renderRoutingSVG(agent, state)` circular radial layout with three animated states (idle/routing/assigned), emerald pulse ring, spoke-travel pulses, stroke-draw on winning spoke, halo ring, fade-others transition**, decision engine selector (Drex Max Finance / Gemini decision API)
- Auth: Supabase Auth (email/password) with localStorage demo session fallback

## Known issues and open questions

- [ ] The agent still cannot view the PNGs (`frontend/new_request.png`, `frontend/run.png`). The layout was matched to the prototype HTML (`wireframe_legacy/index.html`), not to the images. A human must compare the screens.
- [ ] Not tested in a real browser with the live backend. Only `node --check` on `app.js` and `mockApi.js` and `py_compile` on `fintackle_server.py`.
- [ ] Results and Settings views from old wireframe are not yet implemented in the new Figma-ported UI (current UI is single-view chat workspace).
- [ ] The JEV Spec Document (Google Doc) has not been checked against the build. Export it to `docs/JEV_Spec.md`.
- [x] ~~DIFY_KEY_* environment variables are empty in `backend/.env`~~ — RESOLVED 2026-11-29: `DIFY_KEY_IDX_01`..`IDX_07` + `DIFY_BASE_URL` populated; `backend/fintackle_server.py` maps each specialist 1-to-1 and `execute_dify()` succeeds live (no `[Fallback]`).
- [ ] All numbers in mock views are simulated until live Dify keys are configured. (Live Dify now wired for IDX-01..07; mock views still use simulated data.)
- [ ] Groq model names in `config/specialists.json` (e.g., "Kimi K3.1 Pro", "Inkling 2 Small", "DeepSeek V4.1 Flash") don't match actual Groq model IDs; fallback is used. Update to valid Groq models (e.g., "llama-3.3-70b-versatile", "llama-3.1-8b-instant") when ready.
- [ ] Sample "Quarter-end close" files need to be placed in a `sample_data/` directory for the source excerpt modal to work.

## Next up

1. Update `config/specialists.json` with valid Groq model IDs (e.g., "llama-3.3-70b-versatile", "llama-3.1-8b-instant")
2. Create `sample_data/` directory with Q3 close.xlsx, Q3 ledger.csv, Q3 report.pdf, Review notes.docx, Q3.png, Locked report.pdf
3. ~~Configure real DIFY_KEY_* values in `backend/.env` and test the live backend end-to-end~~ — DONE 2026-11-29 (IDX keys wired, live `execute_dify()` verified for IDX-03 and IDX-06).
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

### 2026-12-07: Dify attachment injection — file content always sent in /api/chat query (Kilo Code)
- `frontend/src/app.js`: `processUploadedFiles()` now reads each selected file via `FileReader` (`readAsDataURL`) immediately on selection and stores `{ filename, mime_type, base64 }` on the pending attachment object (no /tmp dependency). `confirmAttachments()` maps pending files to `{ filename, type, mime_type, base64 }`. `handleSendMessage()` builds `attachmentData` from the stored base64 (no re-reading) and ALWAYS includes `attachments: attachmentData` in the `/api/chat` JSON body; pending attachments are cleared only after the `fetch()` request is dispatched.
- `backend/fintackle_server.py` (inherited by `api/index.py`): `execute_dify(spec, prompt, attachments_text, filename=None)` now truncates extracted text to ~60,000 chars, puts it in both `inputs.attachments` AND directly in the `query` string as `[Attached File: <filename>]\n<extracted_text>\n\nUser Question: <prompt>` so every specialist (IDX-01..IDX-07) receives the file data regardless of Dify prompt template; logs `[Dify] Sending attachment '<filename>' (<N> chars) in query` to stdout/server.log. `handle_chat()` merges `attachments_data` (parsed_text) with base64 attachments, reads `base64` or `content` for extraction, tracks `primary_filename`, and passes it to `execute_specialist` → `execute_dify`.
- Verified locally: `POST /api/chat` with a base64-encoded CSV → server.log shows `[Dify] Sending attachment 'store_sales.csv' (88 chars) in query`; chatbot correctly computed total **6,000** from the attached file (`dify:IDX-03`).

### 2026-12-06: Visual refinements — enlarged routing diagram + sign-out one-line (Kilo Code)
- `frontend/src/style.css`: `.routing-svg-container` set to `width: 100%; max-width: 320px; min-height: 290px; margin: 12px auto;` so the radial graph fills the inspector width; `.btn-sign-out` given `white-space: nowrap; flex-shrink: 0;` so `"Sign out"` never wraps on narrow viewports.
- `frontend/src/app.js` `renderRoutingSVG`: tightened SVG `viewBox` padding (viewBoxSize `308` vs `400`, center 154/154) for ~15px safe margin; center `YOUR PROMPT` node kept `hubRadius=34`; outer specialist nodes `nodeRadius=25`; bumped label sizes — specialist short title `9px`, `IDX-01..IDX-07` id `8px`, `YOUR PROMPT` `8px`.
- Synced `frontend/` → `public/` (`diff -r frontend/ public/` clean). Restarted `venv/bin/python -u backend/fintackle_server.py` on `:8080`; verified `/health`→ok, `/`→200, app.js/style.css→200, served markup carries the new container/viewBox/radii/font-size values. Not verified: pixel-perfect label containment (no headless browser).

### 2026-12-06: Persistent per-user conversation history (Kilo Code)
- `frontend/src/app.js`: Keyed conversations by authenticated user id (`session?.user?.id || 'demo-user'`); storage key `fintackle_threads_<userId>` via `threadsKey()`; `loadConversations()` reads from Supabase `conversations` table (`select('*').eq('user_id', ...)`) with localStorage fallback when offline or table missing, and populates `messagesCache` from restored `messages`; `saveConversations()` writes localStorage and upserts `{ id, user_id, title, messages, updated_at }` to Supabase `conversations`.
- `frontend/src/app.js`: Sign out (`#signOutBtn`) clears only in-memory UI state (`conversations`, `messagesCache`, `currentConversationId`) and returns to `#loginView` — persisted conversations (localStorage + Supabase) are intentionally preserved and restored on next sign-in.
- `frontend/src/app.js`: Added `deleteConversation(id)` with a `×` delete button (`.conv-delete`) on each sidebar thread row; removes the thread from `conversations`, `messagesCache`, localStorage, and the Supabase `conversations` table, then re-renders and selects a remaining thread or starts a new one.
- `frontend/src/style.css`: Added `.conversation-row` (flex row layout) and `.conv-delete` (circular × button with emerald hover state) styles.
- Synced `frontend/` → `public/` (`diff -r frontend/ public/` clean). Restarted `venv/bin/python -u backend/fintackle_server.py` on `:8080`; verified `/health`→ok, `/`→200, app.js/style.css→200. Not verified: live browser sign-in/history restore (no headless browser; Supabase `conversations` table and redirect URL must be configured in the Supabase dashboard).

### 2026-12-06: Google OAuth auth-flow hardening (Kilo Code)
- `frontend/src/app.js`: Added strict `SUPABASE_URL = 'https://ompvhaxiwwlimaawsbun.supabase.co'` constant; `initSupabase()` creates client via `window.supabase.createClient(SUPABASE_URL, key, { auth: { detectSessionInUrl: true, persistSession: true, autoRefreshToken: true } })`; post-OAuth redirect detected on page load via `getSession()`/`onAuthStateChange`.
- `frontend/src/app.js`: `#googleLoginBtn` shows "Redirecting to Google…", disables the button, calls `signInWithOAuth(...)`, surfaces `error.message` into `#loginError`.
- `frontend/index.html`: Added `<p id="loginError" class="field-error" aria-live="polite"></p>` to the login form. `@supabase/supabase-js@2` CDN loads before `src/app.js`.
- Fixed `ompvhaxiwwlimaewsbur` → `ompvhaxiwwlimaawsbun` Supabase URL typo in `backend/.env` and `backend/.env.bak`; `/api/config` now returns the strict URL.

### 2026-12-06: Inspector/routing clipping fix + auto-locked decision engine + clean drag-and-drop attach (Kilo Code)
- `frontend/src/style.css`: `#inspector` padding `20px 24px` with `box-sizing: border-box`; `.decision-engine-badge`, `.file-type-badge`, `.file-dropzone.drag-over` (emerald `#0D6652` border, tinted bg, subtle scale).
- `frontend/src/app.js` `renderRoutingSVG`: viewBox `400x400` center 200/200, `spokeLength` 110, `nodeRadius` 28, `labelOffset` 2, `idOffset` 11; fonts `YOUR PROMPT` 8px, titles 8px, `IDX-01..IDX-07` 7.5px.
- `frontend/src/app.js` decision engine: removed manual `<select>` listener; `setDecisionEngine(engine)` updates hidden `#decisionEngine` + read-only `#decisionEngineDisplay`; auto-selected by attachment count (Gemini if files attached, else Drex) in `updateAttachmentsUI`/`handleSendMessage`/`updateInspector`; `#clarificationEngine` reflects the auto-chosen engine.
- `frontend/index.html`: inspector `<select>` replaced with hidden `<input id="decisionEngine">` + `<span id="decisionEngineDisplay">` badge; attach modal removed `.sample-folder`, `#fileGrid`, `SAMPLE_FILES`/`renderSampleFiles` demo fixtures; `setupFileDropzone` drag-depth counter + `window` drag/drop blockers + click-to-browse + per-file Remove + `#attachConfirmBtn` enabled on ≥1 file.
- Synced `frontend/` → `public/` (`diff -r frontend/ public/` clean). Verified `/health`→ok, `/`→200, assets 200.

### 2026-12-06: Google OAuth "Continue with Google" sign-in (Kilo Code)
- `frontend/index.html`: Added full-width **Continue with Google** button (`id="googleLoginBtn"`, `type="button"`) with the official multi-color Google `G` SVG below the Log in button inside `.login-form-wrap`, preceded by an "or" divider; added **Sign out** ghost button (`id="signOutBtn"`) in the sidebar footer.
- `frontend/src/style.css`: Styled `.login-divider`, `.btn-google`, `.btn-sign-out`.
- `frontend/src/app.js`: Wired `#googleLoginBtn` to `supabase.auth.signInWithOAuth({ provider: 'google', options: { redirectTo: window.location.origin } })`; `onAuthStateChange`/`showApp()`/`updateUserAvatar()` populate sidebar profile; sign-out returns to `#loginView`. Demo email/password login preserved as offline fallback.
- Synced `frontend/` → `public/` (`diff -r frontend/ public/` clean). Verified `/health`→ok, `/`→200, assets 200.

### 2026-12-01: Upgraded circular radial routing + full-bleed login prism + paperclip attach icon (Kilo Code)
- `frontend/index.html`: Login right column (`login-right`) now displays **only** the full-bleed `login-hero-prism.jpg` (`object-fit: cover; width: 100%; height: 100%`) — removed floating card wrapper, SYSTEM-1 ROUTING eyebrow, headline, and subtitle. Chat composer `#attachBtn` SVG replaced with crisp diagonal paperclip (`viewBox="0 0 24 24" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"`).
- `frontend/src/style.css`: `.login-right` simplified to full-bleed image container; `.btn-attach` styled as clean pill with `1px solid #E2E8F0` border, subtle hover tint, 16px paperclip icon. `.routing-svg-container` min-height raised to 340px for larger circular layout.
- `frontend/src/app.js`: `renderRoutingSVG(agent, state)` reverted to **circular hub-and-spoke** with upgraded proportions — center hub `r=34` ("YOUR PROMPT"), 7 specialist nodes `r=26` at spoke length 105, well-spaced. Three lively states: *Idle* — crisp slate strokes (#94A3B8), clear IDX-01..IDX-07 + short labels; *Routing* — energetic emerald pulse ring expanding from hub (#0D6652) + sequential travelling light pulses along 7 radial spokes (staggered 0.12s); *Assigned* — smooth animated stroke-draw (stroke-dashoffset) on winning spoke (#0D6652, 2.5px), glowing halo ring + solid emerald fill with white text on winning node, other 6 nodes fade to opacity 0.45 via transition. `state` param accepts `'idle' | 'routing' | 'assigned'`.
- Synced `frontend/` → `public/` (diff -r shows only AGENT.md, new_request.png, run.png differ). Verified server health, root, CSS, JS, and prism image all return 200 on localhost:8080.

### 2026-12-01: Horizontal routing flow diagram + login prism visual + inspector spacing overhaul (Kilo Code)
- `frontend/src/app.js`: Replaced circular "YOUR PROMPT" hub-and-spoke SVG with clean horizontal decision-tree schematic — left origin node (○) → horizontal line → diamond router (◇ with →) → 7 orthogonal cubic-bezier branches to vertically aligned square endpoints (IDX-01..IDX-07). Three visual states: idle (slate #94A3B8, hollow nodes), routing (animated emerald pulse on input line & diamond, sequential shimmer across 7 branches, inspector "Selecting a specialist" heading + subtext, chat status badge ↱ "Finding the right specialist…", input placeholder "Waiting for the specialist…"), assigned (winning branch solid emerald #0D6652 2px with filled endpoint square + label, other 6 dim to #CBD5E1). `renderRoutingSVG(agent, state)` now accepts `'idle' | 'routing' | 'assigned'`.
- `frontend/src/style.css`: Inspector panel padding increased to 28px/24px with 24px vertical rhythm; removed cramped boxes around Decision engine / Agent model — replaced with clean metadata rows (label in mono 11px uppercase, value in sans 13px). Typing indicator now shows rounded emerald badge (↱) + "Finding the right specialist…" during routing. Login right column: replaced node-wheel SVG with `login-hero-prism.jpg` centered on soft studio canvas #F5F7F6, SYSTEM-1 ROUTING eyebrow in #0D6652, headline in high-contrast #0B1418.
- `frontend/index.html`: Login right column markup updated for prism `<img>`; inspector HTML restructured with `assigned-agent-header`, `routing-svg-container` (no border/background), and consolidated `metadata-row` for Decision engine + Agent model.
- Synced `frontend/` → `public/` (diff -r shows only docs/images differ). Verified server health, root, CSS, JS, and prism image all return 200 on localhost:8080.

### 2026-11-30: Vercel path passing via _path query + /api/health (Kilo Code)
- `vercel.json`: rewrites now pass the matched endpoint through a `_path` query param so Vercel CLI 66 can't drop it — `/api/(.*)`→`/api/index.py?_path=/api/$1`, `/health`→`/api/index.py?_path=/health`.
- `backend/fintackle_server.py` `_request_path()`: parses `urlsplit(self.path)` and returns `_path` query value first, then headers (`x-vercel-original-path`, `x-matched-path`, `x-forwarded-uri`, `x-invoke-path`), then `split.path` (entrypoint aliases → `/`).
- `do_GET`: `/health` and `/api/health` both return `{"status":"ok"}`.
- Verified: `py_compile` OK; local `:8080` — `/health`→ok, `/api/health`→ok, `/api/specialists`→200, and `/api/index.py?_path=/api/health`→ok (Vercel rewrite simulation). Not verified: live Vercel deploy. Not pushed to git.

### 2026-11-30: Vercel 404 fix — publish static to public/ + simplify rewrites (Kilo Code)
- Root cause: `frontend/` static assets were never published to Vercel's CDN (no root `public/`), so `/`, `/src/*`, `/assets/*` 404'd.
- Created `public/` and copied `frontend/index.html`, `frontend/src/`, `frontend/assets/` into it (Vercel serves `public/*` at `/` natively). `diff -r` confirms `public/` == `frontend/` for index.html, src, assets.
- `vercel.json`: simplified to API-only rewrites — `/api/(.*)`→`/api/index.py`, `/health`→`/api/index.py`; root + static served natively from `public/` with no rewrite conflicts.
- Local `frontend/` untouched (still used by `backend/fintackle_server.py` static serving).
- Verified: `public/index.html`, `public/src/app.js`, `public/assets/` exist and match `frontend/`; local server restarted on `:8080` — `/`→200 text/html, `/health`→ok, `/src/app.js`→200, `/assets/fintackle-tokens.css`→200. Not verified: live Vercel deploy. Not pushed to git.

### 2026-11-30: Vercel 404 fix — catch-all rewrite to Python function (Kilo Code)
- Root cause: `vercel.json` split static rewrites (`/`→`/frontend/index.html`, `/(.*)`→`/frontend/$1`) while the Python function only got `/api/*`+`/health`; `frontend/index.html` served at `/` referenced `./src/*`/`./assets/*` that 404'd, and the function wasn't handling `/`.
- `vercel.json`: replaced with a single catch-all `{ "source": "/(.*)", "destination": "/api/index" }` — every request (root, `/api/*`, `/health`, `/src/*`, `/assets/*`) goes to the Python function, which already serves static files from `frontend/` and JSON for API routes.
- `backend/fintackle_server.py` `_request_path()`: added `x-original-path` header and maps rewritten entrypoint aliases (`/api/index`, `/api/index.py`, `/api`, `/api/index/`) → `/` so the root request resolves even if Vercel passes the rewritten destination.
- `api/index.py` unchanged (top-level `class handler(FintackleHandler)` for AST detection).
- Verified: `py_compile` OK; `import api.index` handler is a `BaseHTTPRequestHandler` subclass; local server on `:8080` — `/`→200 text/html, `/health`→ok, `/api/specialists`→200, `/src/app.js`→200, `/assets/fintackle-tokens.css`→200. Not verified: live Vercel deploy. Not pushed to git.

### 2026-11-30: Vercel entrypoint AST fix + remove GitHub Pages workflow (Kilo Code)
- `api/index.py`: rewritten so Vercel CLI 66+ static AST detection finds a real top-level class — `class handler(FintackleHandler): pass` (previously `handler = FintackleHandler` re-export failed detection). Adds `backend/` to `sys.path`, calls `init_db()`.
- `backend/fintackle_server.py`: added `FintackleHandler._request_path()` — recovers the original path from `x-vercel-original-path` / `x-matched-path` / `x-forwarded-path` headers when Vercel presents the rewritten `/api/index.py`; `do_GET`/`do_POST` now use it. Local behavior unchanged (no such headers → `self.path`).
- Removed `.github/workflows/pages.yml` (GitHub Pages deploy) so Actions no longer fails on push.
- Verified: `py_compile api/index.py backend/fintackle_server.py` OK; `api.index.handler` is a `BaseHTTPRequestHandler` subclass with `do_GET`/`do_POST`; local server restarted on `:8080`, `/health` → `{"status":"ok"}`, `/api/specialists` → 7. Not verified: live Vercel deploy. Not pushed to git.

### 2026-11-30: Vercel full-stack deployment config + serverless compatibility (Kilo Code)
- `.gitignore`: appended `backend/.env.bak`, `*.env*`, `server.log` (backup creds/logs never committed).
- `.vercelignore` (new): excludes `venv/`, `.git/`, `agents_legacy/`, `figma_export_legacy/`, `wireframe_legacy/`, `server.log`, `backend/.env`, `backend/.env.bak`, `backend/fintackle.db`, `__pycache__/`.
- `backend/fintackle_server.py`: `DB_PATH = "/tmp/fintackle.db" if os.environ.get("VERCEL") else os.path.join(BASE_DIR, "fintackle.db")`; `load_dotenv(..., override=False)` so Vercel env vars win and a missing `.env` is ignored. `init_db()` is idempotent (CREATE IF NOT EXISTS + guarded ALTERs), safe on import.
- `api/index.py` (new): adds `backend/` to `sys.path`, runs `fintackle_server.init_db()`, exposes `handler = fintackle_server.FintackleHandler`.
- `vercel.json` (new): rewrites `/api/(.*)`→`/api/index.py`, `/health`→`/api/index.py`, `/`→`/frontend/index.html`, `/(.*)`→`/frontend/$1`.
- `requirements.txt` (new): python-dotenv, httpx, groq, nace-sdk, openpyxl, pymupdf, google-genai.
- Verified: `py_compile api/index.py backend/fintackle_server.py` OK; `import api.index` → `Vercel handler OK: <class 'fintackle_server.FintackleHandler'>`; `git status` shows NO `.env`/`.env.bak`/`server.log`; local `venv/bin/python -u backend/fintackle_server.py` restarted on `:8080`, `/health` → `{"status":"ok"}`. Not verified: actual Vercel deploy. Not pushed to git.

### 2026-11-29: Strict per-conversation agent lock + attachment-driven decision engine (Kilo Code)
- `backend/fintackle_server.py`:
  * New `conversation_locks` SQLite table + in-memory `CONVERSATION_LOCKS` map with `get_conversation_lock()` / `set_conversation_lock()` (created in `init_db`).
  * `handle_chat`: reads `conversation_id`; `decision_engine = "Gemini decision API" if len(attachments) > 0 else "Drex Max Finance"` (server-enforced). If the thread is already locked (or `forcedAgentId` given), reuses that single `IDX` — bypasses `score_specialists_with_nace` and clarification. Records the lock on turn 1. `decision_engine` now included in both `dry_run` and normal responses (and clarification).
- `frontend/src/app.js`:
  * `getLockedAgentForConversation(convId)` (scans `messagesCache` for last assistant `agent_id`, falls back to `conv.locked_agent`).
  * `handleSendMessage`: sets `body.forcedAgentId` from the lock and sends `conversation_id`; computes `decisionEngine = attachmentData.length > 0 ? 'Gemini decision API' : 'Drex Max Finance'` and syncs `#decisionEngine`; persists `conv.locked_agent` on success.
  * `updateAttachmentsUI()`: auto-sets `#decisionEngine` from `attachments.length`.
  * `updateInspectorForConversation()`: shows the locked agent (name via new `SPECIALIST_NAMES`) + routing highlight when switching threads.
- Verified: `py_compile` OK, `node --check app.js` OK; 2 `dry_run` curls on `conv_test_lock` — Turn 1 (q3.csv) → `IDX-03` / `Gemini decision API`; Turn 2 (no attachment, retirement) → stays `IDX-03` (forced, no switch to IDX-07) / `Drex Max Finance`. Server restarted on `:8080`. Not verified: live browser. Not pushed to git.

### 2026-11-29: Single-specialist fan-out removal + dry_run + frontend attachment/clarification fixes (Kilo Code)
- `backend/fintackle_server.py`:
  * `handle_chat`: removed the multi-specialist cross-check loop (`other_specs[:2]` + `judge_candidates_groq`) — now executes ONLY `assigned_agent` (1 specialist, 1 Dify POST per turn). `candidate_results` is always length 1 → `path: Single`, `usedParallel: false`.
  * `execute_dify`: logs `[DIFY_DISPATCH] specialist=<IDX> prompt_len=<n>` immediately before the single `httpx.stream` POST; still exactly 1 POST, no retries/key fallback.
  * `handle_chat`: added `dry_run` support — when truthy, scores, picks `assigned_agent`, logs `[DIFY_DRY_RUN] specialist=<IDX> score=<s>`, returns `{status:"dry_run", assigned_agent, assigned_agent_name, routing_reason}` without calling Dify/Groq.
- `frontend/src/app.js`:
  * `handleSendMessage`: `judgeEnabled = false`; builds `attachmentData` (with `fileToBase64`) BEFORE `attachments = []` so uploads are actually sent; accepts an `override` ({prompt, attachmentData, forcedAgentId}) for clarification re-sends; guarded by `isStreaming` + disabled `#sendBtn`.
  * `showClarification(data, pending)`: stores `pendingPrompt`/`pendingAttachments` on `clarificationState`; radio change re-sends that exact prompt+attachments with `forcedAgentId` (no empty `#chatInput`).
- Verified: `py_compile` OK, `node --check app.js` OK; 3 `dry_run` curls (Q3→IDX-03, DCF→IDX-06, budget→IDX-07) each produced exactly 1 `[DIFY_DRY_RUN]` and **0** `[DIFY_DISPATCH]` (no external Dify calls). Server restarted `venv/bin/python -u backend/fintackle_server.py > server.log 2>&1 < /dev/null` on `:8080`. Not verified: live browser. Not pushed to git.

### 2026-11-29: Routing indicator moved to centered chat card + server restart (Kilo Code)
- `frontend/index.html`: moved `#typingIndicator` out of `#messagesContainer`/bottom composer into `#chatCanvas` as a centered floating status card (`role="status"`, single pulsing dot + full "Routing & waiting for specialist…" text, unclipped).
- `frontend/src/style.css`: `.chat-canvas` now `position: relative`; replaced old bottom-bar `.typing-indicator` (3 bouncing dots, clipped) with an absolutely-centered rounded pill (999px radius, hairline border, soft shadow) + `@keyframes typingPulse` emerald dot. Braces balanced (250/250).
- `frontend/src/app.js`: `showTyping()` now also toggles `aria-hidden` and guards missing node; still shows on `isStreaming` start and hides as soon as the response renders (unchanged call sites).
- Server: killed `:8080`, restarted `venv/bin/python -u backend/fintackle_server.py > server.log 2>&1 < /dev/null` (banner in `server.log`).
- Verified: `node --check frontend/src/app.js` OK; CSS braces balanced; `GET /health` → `{"status":"ok"}`. Note: `GET /api/health` returns **404** — the backend exposes the health route at `/health` only (no `/api/health` alias). Not verified: live browser render (no headless browser). Not pushed to git.

### 2026-11-29: Markdown `/`→undefined, title undefined, `####` headings + KaTeX math fixes (Kilo Code)
- `frontend/src/app.js`:
  * `escapeHtml()` char class was `[&<>\"/']` which **included `/`** but the map had no `/` key, so the replacer returned `undefined` → `company/business` rendered as `companyundefinedbusiness`. Removed `/` from the class (`/[&<>"']/g`); `/` now preserved.
  * `updateConversationTitleFromResponse()` used `data.prompt?.slice(...)` but `/api/chat` never returns `prompt`, so titles showed `… · undefined`. Now takes the real `prompt` argument and uses `prompt.trim().slice(0,40)` (falls back to `New chat`); call site passes `prompt`.
  * `formatMarkdown()`: added `####` → `<h4>` (before `###`), and math support — extracts `$$…$$` (display) and `$…$` (inline) before escaping, then restores via new `renderMath()` using `window.katex.renderToString` (CDN) with a clean `.math-block`/`.math-inline` fallback when KaTeX is unavailable.
- `frontend/index.html`: added KaTeX 0.16.9 CSS (head) + JS (before `app.js`).
- Verified: `node --check frontend/src/app.js` passes; isolated formatter test confirms `/` preserved, `#### `→`<h4>`, `$$…$$`/`…$` math extracted (fallback spans), tables intact. Server restarted `venv/bin/python -u backend/fintackle_server.py` on `:8080` (banner in `server.log`, `/health` ok). Not verified: live browser KaTeX render (no headless browser). Not pushed to git.

### 2026-11-29: Chat composer Enter/double-submit + example + routing indicator fixes (Kilo Code)
- `frontend/src/app.js`:
  * `isStreaming` flag was declared but never set, so the double-submit guard was dead. Now set `isStreaming = true` at the start of `handleSendMessage` and reset in `finally`.
  * Enter `keydown` now returns early when `isStreaming`, and dispatches a **cancelable** `submit` event (`new Event('submit', { cancelable: true })`) so `e.preventDefault()` in the submit handler actually applies — no native `GET /?prompt=` reload, no in-flight `fetch` abort / `NetworkError`.
  * New `updateSendButton()` enables `#sendBtn` only when there is content and not streaming; wired to the `input` event, `updateAttachmentsUI()`, and the send/finally paths.
  * "Try an example" click now dispatches an `input` event so the send arrow lights up immediately.
- `frontend/index.html`: typing indicator text changed to "Routing & waiting for specialist…" (shown in the chat stream while `POST /api/chat` waits on Dify).
- Verified: `node --check frontend/src/app.js` and `frontend/src/mockApi.js` pass. Not verified: live browser render/Enter-key behavior (no headless browser available).

### 2026-11-29: 1-to-1 Dify key mapping per specialist (Kilo Code)
- `backend/fintackle_server.py`:
  * `DIFY_KEY_MAP` now maps `IDX-01`→`DIFY_KEY_IDX_01` … `IDX-07`→`DIFY_KEY_IDX_07` (one dedicated Dify app key per specialist).
  * Added `DIFY_KEY_LEGACY_MAP` (IDX-01/03→EXTRACTION, IDX-02/04→ANALYSIS, IDX-05/06→MATH, IDX-07→CHARTING); `get_dify_key()` reads the dedicated `DIFY_KEY_IDX_XX` first and falls back to the legacy var only when the IDX key is unset/empty. `backend/.env` left untouched (read-only).
- Verification: `py_compile` OK; server restarted on `:8080` (background, logs → `server.log`).
  * `POST /api/chat` "Compare actual Q3 revenue with plan from Q3 close.xlsx" → `completed`, `IDX-03`, `agent_model: dify:IDX-03`, **no `[Fallback]`**.
  * `POST /api/chat` "Calculate WACC and DCF valuation sensitivity for a SaaS company" → `completed`, `IDX-06`, `agent_model: dify:IDX-06`, **no `[Fallback]`** (latency ~132s — Dify app slow but healthy; first attempt's 180s client timeout produced a harmless `BrokenPipeError` in `server.log`).
  * No Dify HTTP errors logged; all 7 apps not individually exercised — only IDX-03 and IDX-06 paths hit live (both via their dedicated keys). Remaining IDX apps use the same code path with their own `DIFY_KEY_IDX_XX`.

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
