# Fintackle

Full-stack vertical slice for a university project (CSE299). **Fintackle** takes a mixed financial/technical user prompt, decomposes it into granular, typed sub-tasks using **Nace AI's Drex Max Finance (`drex-max-finance`)** System One model, routes each sub-task based on domain benchmark scores, runs low-confidence sub-tasks through a 3-model parallel verification path (with blind Judge ranking and Sandbox validation), and synthesizes a final verified financial response.

## Key Features

- **System One Prompt Decomposition (`Drex Max Finance`):** Classifies prompts in real time into typed sub-tasks (`Extraction`, `Calculation`, `Code`, `Analysis`, `Chart`) with calibrated confidence scores.
- **Interactive Sub-Task Checklist:** Displays decomposed sub-tasks inside a collapsible, checklist-style breakdown with color-coded category badges.
- **Dynamic Benchmark-Driven Routing:** Routes high-confidence sub-tasks to the top-ranked domain model and updates the live **Benchmark Scores** panel as each sub-task is inspected.
- **Parallel 3-Model Fallback Path:** Any sub-task scoring below the user's selected confidence threshold (e.g., `< 0.85` or `< 0.95`) triggers a 3-model parallel execution panel showing candidate roles, benchmark scores, and Judge/Sandbox verification.
- **Token & Cost Telemetry:** Calculates input/output token usage, routed execution cost, and estimated savings compared to running a single frontier LLM end-to-end.
- **Verified Answer Synthesis:** Generates a structured final response addressing every decomposed sub-task via Groq (`llama-3.1-8b-instant` / active chat model) with an offline fallback synthesizer.

## Folder Structure

```text
backend/
  fintackle_server.py         # Python HTTP server serving both the UI and POST /classify (Drex Max Finance + Groq)
  requirements.txt            # Python dependencies (nace-sdk, groq, python-dotenv)
  .env.example                # Template for NACE_API_KEY and GROQ_API_KEY
frontend/
  index.html                  # App shell and views (New request, Run, Results, Settings)
  src/
    style.css                 # Clean white-mode theme, checklist cards, and responsive tables
    app.js                    # Live /classify integration, benchmark rendering, cost log, and localStorage history
    mockApi.js                # Config loader, comparison aggregations, and offline fallback decomposition
    data/
      benchmarks.json         # Benchmark scores by category/model
      models.json             # Model catalog + cost/latency metadata
      examples.json           # Example financial prompts
      benchmarks.js           # Window-exposed benchmark data
      models.js
      examples.js
.github/workflows/pages.yml   # Deploys frontend/ to GitHub Pages on push to main
```

## How to Run Locally

### 1. Configure Environment Variables
Create a `.env` file inside `backend/` (never commit this file to Git):

```bash
cd backend
cp .env.example .env
# Add your keys inside backend/.env:
# NACE_API_KEY=nace_sk_...
# GROQ_API_KEY=gsk_...
```

### 2. Install Dependencies & Start the Server
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
python backend/fintackle_server.py
```

### 3. Open the App
Open **`http://localhost:8080`** in your browser. The Python server serves both the static `frontend/` interface and the live `/classify` API endpoint on port `8080`. *(If the backend is offline, the frontend automatically degrades gracefully into local preview mode).*

## API Endpoint (`POST /classify`)

- **Request:**
  ```json
  { "prompt": "Extract the revenue table, calculate profit margin growth, and plot a bar chart." }
  ```
- **Response:**
  ```json
  {
    "system": "Fintackle",
    "model_used": "drex-max-finance",
    "answer_model": "llama-3.1-8b-instant",
    "tasks": [
      { "id": "t1", "type": "Extraction", "label": "...", "category": "extraction", "confidence": 0.99 }
    ],
    "verified_answer": "...",
    "all_scores": { "extraction": 0.99, "math": 0.96, "coding": 0.04, "analysis": 0.88, "charting": 0.95 },
    "latency_ms": 640.5
  }
  ```

## GitHub Pages

`.github/workflows/pages.yml` deploys `frontend/` automatically when `main` is updated. When hosted statically on GitHub Pages without a running local Python server, the UI uses its built-in fallback mode.
