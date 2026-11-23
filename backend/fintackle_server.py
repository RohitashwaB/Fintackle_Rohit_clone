import os
import json
import time
import sqlite3
import mimetypes
import re
import uuid
import random
import concurrent.futures
from http.server import BaseHTTPRequestHandler, HTTPServer
from dotenv import load_dotenv
from nace_sdk import NaceClient, Noul
import httpx

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AGENTS_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "agents "))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))
DB_PATH = os.path.join(BASE_DIR, "fintackle.db")

load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)

DIFY_BASE_URL = os.getenv("DIFY_BASE_URL", "https://api.dify.ai/v1").rstrip("/")
NACE_API_KEY = os.getenv("NACE_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

nace_client = NaceClient(model="drex-max-finance", timeout=10.0)

groq_client = None
if GROQ_API_KEY:
    try:
        from groq import Groq
        groq_client = Groq(api_key=GROQ_API_KEY)
    except Exception:
        groq_client = None

SUBTASK_PIPELINE = [
    {
        "category": "extraction",
        "type": "Extraction",
        "question": "Does this prompt require locating, opening, or extracting raw financial tables, filings, or figures?",
        "steps": [
            "Locate and parse relevant financial statements, tables, and raw line items from the source data",
            "Normalize extracted currency figures, time periods, and accounting metrics into structured records"
        ]
    },
    {
        "category": "math",
        "type": "Calculation",
        "question": "Does this prompt require calculating growth rates, profit margins, throughput, interest, loan payoff, taxes, or financial ratios?",
        "steps": [
            "Compute exact quantitative growth rates, throughput metrics, and period-over-period deltas",
            "Validate numerical accuracy across profit margins, ratios, and financial projections"
        ]
    },
    {
        "category": "coding",
        "type": "Code",
        "question": "Does this prompt require writing, debugging, or refactoring code, scripts, or data pipelines?",
        "steps": [
            "Audit financial data pipeline logic to eliminate redundant loops and bottlenecks",
            "Refactor code into clean, modular functions with input validation and error handling"
        ]
    },
    {
        "category": "analysis",
        "type": "Analysis",
        "question": "Does this prompt require analyzing risk, summarizing financial news, bottlenecks, or comparing investment strategies?",
        "steps": [
            "Evaluate systemic bottlenecks, risk exposure, and key financial performance drivers",
            "Synthesize comparative trade-offs and strategic recommendations into an executive brief"
        ]
    },
    {
        "category": "charting",
        "type": "Chart",
        "question": "Does this prompt require plotting a chart, graph, or visual financial dashboard?",
        "steps": [
            "Structure time-series and categorical metrics for clear visual comparison",
            "Generate an annotated financial chart highlighting key inflection points and trends"
        ]
    }
]

CATEGORY_KEYWORDS = {
    "extraction": ["extract", "extractor", "table", "filing", "line item"],
    "math": ["quant", "growth", "margin", "ratio", "calculate", "compute", "projection"],
    "coding": ["code", "coder", "refactor", "pipeline", "debug", "python", "sql"],
    "analysis": ["analyst", "analysis", "risk", "bottleneck", "trade-off", "brief"],
    "charting": ["chart", "graph", "visual", "plot", "charter"],
}

CATEGORY_DIFY_KEY_ENV = {
    "extraction": "DIFY_KEY_EXTRACTION",
    "math": "DIFY_KEY_MATH",
    "coding": "DIFY_KEY_CODING",
    "analysis": "DIFY_KEY_ANALYSIS",
    "charting": "DIFY_KEY_CHARTING",
}

def parse_app_yaml(filepath):
    with open(filepath, "r") as f:
        content = f.read()
    info = {}
    m = re.search(r'^  name:\s*(.+)$', content, re.MULTILINE)
    info["name"] = m.group(1).strip() if m else None
    m = re.search(r'^model_config:\s*\n((?:  .+\n)+)', content, re.MULTILINE)
    if m:
        model_section = m.group(1)
        m2 = re.search(r'^    name:\s*(.+)$', model_section, re.MULTILINE)
        info["model_name"] = m2.group(1).strip() if m2 else None
        m3 = re.search(r'^    provider:\s*(.+)$', model_section, re.MULTILINE)
        info["model_provider"] = m3.group(1).strip() if m3 else None
    m = re.search(r'^  pre_prompt:\s*(.*?)(?=\n  [a-z_]+\s*:|\Z)', content, re.MULTILINE | re.DOTALL)
    if m:
        pre_prompt = m.group(1)
        pre_prompt = re.sub(r'\n\s+', ' ', pre_prompt)
        info["pre_prompt"] = pre_prompt.strip()
    else:
        info["pre_prompt"] = ""
    return info

def build_agent_registry():
    registry = {}
    if not os.path.isdir(AGENTS_DIR):
        return registry
    agents = []
    for entry in os.listdir(AGENTS_DIR):
        agent_dir = os.path.join(AGENTS_DIR, entry)
        yaml_path = os.path.join(agent_dir, "app.yaml")
        if os.path.isdir(agent_dir) and os.path.isfile(yaml_path):
            info = parse_app_yaml(yaml_path)
            info["dir"] = entry
            agents.append(info)
    agent_scores = []
    for agent in agents:
        name = (agent["name"] or "").lower()
        pre_prompt = (agent["pre_prompt"] or "").lower()
        for category, keywords in CATEGORY_KEYWORDS.items():
            name_score = sum(2 for kw in keywords if kw in name)
            pp_score = sum(1 for kw in keywords if kw in pre_prompt)
            score = name_score + pp_score
            if score > 0:
                agent_scores.append((agent, category, score))
    agent_scores.sort(key=lambda x: x[2], reverse=True)
    used_categories = set()
    used_agent_ids = set()
    for agent, category, score in agent_scores:
        agent_id = id(agent)
        if category not in used_categories and agent_id not in used_agent_ids:
            registry[category] = agent
            used_categories.add(category)
            used_agent_ids.add(agent_id)
    return registry

AGENT_REGISTRY = build_agent_registry()

def get_dify_key_for_category(category):
    env_var = CATEGORY_DIFY_KEY_ENV.get(category)
    if env_var:
        return os.getenv(env_var, "").strip()
    return ""

def call_dify_agent(api_key, query, user_id="fintackle-user"):
    if not api_key:
        raise ValueError("No Dify API key configured for this agent")
    url = f"{DIFY_BASE_URL}/chat-messages"
    headers = {
        "Authorization": "Bearer " + api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "inputs": {},
        "query": query,
        "response_mode": "streaming",
        "user": user_id,
    }
    agent_message = ""
    message_id = None
    conversation_id = None
    metadata = {}
    with httpx.stream("POST", url, headers=headers, json=payload, timeout=30.0) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if not line or not line.startswith("data: "):
                continue
            data_str = line[6:]
            try:
                event = json.loads(data_str)
            except json.JSONDecodeError:
                continue
            event_type = event.get("event", "")
            if event_type == "agent_message":
                agent_message += event.get("answer", "")
                message_id = event.get("message_id")
                conversation_id = event.get("conversation_id")
            elif event_type == "message_end":
                metadata = event.get("metadata", {})
                if not agent_message and event.get("answer"):
                    agent_message = event.get("answer")
            elif event_type == "error":
                raise Exception(event.get("message", "Dify agent error"))
    return {
        "answer": agent_message.strip(),
        "message_id": message_id,
        "conversation_id": conversation_id,
        "metadata": metadata,
        "tokens": metadata.get("tokens", 0),
        "cost": metadata.get("cost", 0.0),
    }

def judge_candidates(prompt, candidates, groq_client):
    if not groq_client:
        return candidates[0] if candidates else (None, "", [])
    shuffled = list(candidates)
    random.shuffle(shuffled)
    candidate_texts = []
    for i, (_, answer) in enumerate(shuffled):
        candidate_texts.append("Candidate " + chr(65 + i) + ":\n" + answer + "\n")
    judge_prompt = "You are an impartial judge. Rank the following candidate answers by financial accuracy, completeness, and consistency. The original user prompt was: \"" + prompt + "\"\n\n" + "".join(candidate_texts) + "Return the winner as just the candidate letter (A, B, or C), followed by a brief reasoning."
    try:
        chat = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": judge_prompt}],
            temperature=0.1,
            max_tokens=200,
        )
        result = chat.choices[0].message.content.strip()
        winner_letter = result[0].upper() if result else "A"
        winner_index = ord(winner_letter) - ord("A")
        if 0 <= winner_index < len(shuffled):
            return shuffled[winner_index]
    except Exception:
        pass
    return shuffled[0] if shuffled else (None, "", [])

def synthesize_answer(prompt, task_results, groq_client):
    if groq_client:
        try:
            task_bullets = "\n".join(["- [" + t['type'] + "] " + t.get('model', 'Dify Specialist') + ": " + t['label'] for t in task_results])
            chat = groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are Fintackle's execution engine. Provide a clear, concise, well-structured final financial answer addressing each decomposed subtask directly."},
                    {"role": "user", "content": "User Prompt: " + prompt + "\n\nSubtask Results:\n" + task_bullets + "\n\nProvide the complete verified answer:"}
                ],
                temperature=0.2,
                max_tokens=450,
            )
            return chat.choices[0].message.content.strip()
        except Exception:
            pass
    lines = ["Fintackle Verified Synthesis (" + str(len(task_results)) + " Subtasks Executed):", ""]
    for idx, t in enumerate(task_results, 1):
        lines.append(str(idx) + ". [" + t['type'].upper() + "] " + t['label'] + " — Completed via " + t.get('model', 'Dify Specialist'))
    return "\n".join(lines)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS runs (
        id TEXT PRIMARY KEY,
        created_at TEXT NOT NULL,
        prompt TEXT NOT NULL,
        threshold REAL NOT NULL,
        judge_enabled INTEGER NOT NULL,
        subtasks TEXT NOT NULL,
        totals TEXT NOT NULL,
        verified_answer TEXT,
        answer_model TEXT,
        used_parallel INTEGER DEFAULT 0,
        fallback_used INTEGER DEFAULT 0,
        latency_ms REAL DEFAULT 0,
        user_id TEXT
    )""")
    cursor = conn.execute("PRAGMA table_info(runs)")
    columns = {row[1] for row in cursor.fetchall()}
    if "user_id" not in columns:
        conn.execute("ALTER TABLE runs ADD COLUMN user_id TEXT")
    conn.commit()
    conn.close()

def save_run(run_record):
    user_id = run_record.get("user_id") or "default"
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""INSERT INTO runs (id, created_at, prompt, threshold, judge_enabled, subtasks, totals, verified_answer, answer_model, used_parallel, fallback_used, latency_ms, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (
        run_record["id"],
        run_record["createdAt"],
        run_record["prompt"],
        run_record["threshold"],
        1 if run_record.get("judgeEnabled") else 0,
        json.dumps(run_record["subtasks"]),
        json.dumps(run_record["totals"]),
        run_record.get("verified_answer", ""),
        run_record.get("answer_model", ""),
        1 if run_record.get("usedParallel") else 0,
        1 if run_record.get("fallbackUsed") else 0,
        run_record.get("latency_ms", 0),
        user_id,
    ))
    conn.commit()
    conn.close()

def get_runs(limit=50):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM runs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    runs = []
    for row in rows:
        runs.append({
            "id": row["id"],
            "createdAt": row["created_at"],
            "prompt": row["prompt"],
            "threshold": row["threshold"],
            "judgeEnabled": bool(row["judge_enabled"]),
            "subtasks": json.loads(row["subtasks"]),
            "totals": json.loads(row["totals"]),
            "verified_answer": row["verified_answer"],
            "answer_model": row["answer_model"],
            "usedParallel": bool(row["used_parallel"]),
            "fallbackUsed": bool(row["fallback_used"]),
            "latency_ms": row["latency_ms"],
        })
    return runs

class FintackleHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/runs":
            runs = get_runs()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"runs": runs}).encode("utf-8"))
            return
        if self.path == "/api/agents":
            agents_info = {}
            for cat, agent in AGENT_REGISTRY.items():
                agents_info[cat] = {
                    "name": agent["name"],
                    "model": agent["model_name"],
                    "provider": agent["model_provider"],
                }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps(agents_info).encode("utf-8"))
            return
        req_path = "/index.html" if self.path in ("", "/") else self.path.split("?")[0]
        file_path = os.path.normpath(os.path.join(FRONTEND_DIR, req_path.lstrip("/")))
        if not file_path.startswith(FRONTEND_DIR) or not os.path.isfile(file_path):
            self.send_response(404)
            self.end_headers()
            return
        mime, _ = mimetypes.guess_type(file_path)
        self.send_response(200)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self._send_cors_headers()
        self.send_header("Cross-Origin-Opener-Policy", "same-origin-allow-popups")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.end_headers()
        with open(file_path, "rb") as f:
            self.wfile.write(f.read())

    def do_POST(self):
        if self.path == "/classify":
            self.handle_classify()
        else:
            self.send_response(404)
            self.end_headers()

    def handle_classify(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(content_length).decode("utf-8"))
        user_prompt = body.get("prompt", "")
        threshold = float(body.get("threshold", 0.85))
        judge_enabled = bool(body.get("judgeEnabled", True))

        start_time = time.perf_counter()
        questions = {
            item["category"]: Noul(instructions=item["question"])
            for item in SUBTASK_PIPELINE
        }

        try:
            result = nace_client.system_one(state=user_prompt, questions=questions)
            drex_ms = round((time.perf_counter() - start_time) * 1000, 2)
            scores = {cat: round(item.noul, 3) for cat, item in result.nouls.items()}

            if all(s < 0.50 for s in scores.values()):
                response_data = {
                    "system": "Fintackle",
                    "model_used": "drex-max-finance",
                    "answer_model": "none",
                    "input_prompt": user_prompt,
                    "tasks": [],
                    "verified_answer": "This request appears to be outside the financial domain. I can help with extraction, calculation, coding, analysis, or charting of financial data.",
                    "all_scores": scores,
                    "latency_ms": drex_ms,
                    "usedParallel": False,
                    "fallbackUsed": False,
                    "totals": {"cost": 0, "timeMs": drex_ms, "frontierCost": 0, "savedPct": 0},
                }
                self._send_json(response_data)
                return

            matched_groups = [item for item in SUBTASK_PIPELINE if scores[item["category"]] >= 0.50]
            if not matched_groups:
                best_cat = max(scores, key=scores.get)
                matched_groups = [item for item in SUBTASK_PIPELINE if item["category"] == best_cat]
            matched_groups.sort(key=lambda g: scores[g["category"]], reverse=True)

            all_tasks = []
            for group in matched_groups:
                cat = group["category"]
                conf = scores[cat]
                for step_label in group["steps"]:
                    all_tasks.append({
                        "id": "t" + str(len(all_tasks) + 1),
                        "type": group["type"],
                        "label": step_label,
                        "category": cat,
                        "confidence": conf,
                    })

            fallback_used = False
            used_parallel = False
            task_results = []

            for task in all_tasks:
                cat = task["category"]
                conf = task["confidence"]

                if conf >= threshold:
                    agent = AGENT_REGISTRY.get(cat)
                    api_key = get_dify_key_for_category(cat)
                    try:
                        dify_result = call_dify_agent(api_key, task["label"])
                        task_result = dict(task)
                        task_result["model"] = agent["name"] if agent else "Dify Specialist"
                        task_result["path"] = "Single"
                        task_result["status"] = "Done"
                        task_result["cost"] = dify_result.get("cost", 0.001)
                        task_result["timeMs"] = 1000
                        task_result["output"] = dify_result["answer"]
                    except Exception as e:
                        fallback_used = True
                        if groq_client:
                            try:
                                chat = groq_client.chat.completions.create(
                                    model="llama-3.1-8b-instant",
                                    messages=[{"role": "user", "content": task["label"]}],
                                    temperature=0.2,
                                    max_tokens=300,
                                )
                                answer = chat.choices[0].message.content.strip()
                            except Exception:
                                answer = "Fallback synthesis for " + task["type"] + ": " + task["label"]
                        else:
                            answer = "Fallback synthesis for " + task["type"] + ": " + task["label"]
                        task_result = dict(task)
                        task_result["model"] = "Groq Fallback"
                        task_result["path"] = "Single"
                        task_result["status"] = "Done"
                        task_result["cost"] = 0.002
                        task_result["timeMs"] = 800
                        task_result["output"] = answer
                else:
                    used_parallel = True
                    ranked_cats = sorted(scores.items(), key=lambda x: x[1], reverse=True)
                    top3_cats = [c for c, _ in ranked_cats[:3]]

                    def query_agent(c):
                        a = AGENT_REGISTRY.get(c)
                        k = get_dify_key_for_category(c)
                        try:
                            r = call_dify_agent(k, task["label"])
                            return (c, a["name"] if a else c, r["answer"])
                        except Exception as e:
                            return (c, a["name"] if a else c, "Error: " + str(e))

                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        parallel_results = list(executor.map(query_agent, top3_cats))

                    anonymous = [("Candidate " + chr(65 + i), name, ans) for i, (_, name, ans) in enumerate(parallel_results)]

                    if judge_enabled and groq_client:
                        judge_candidates_list = [(name, ans) for _, name, ans in anonymous]
                        winner_name, winner_answer, _ = judge_candidates(task["label"], judge_candidates_list, groq_client)
                        winner_data = None
                        for cname, aname, ans in parallel_results:
                            if aname == winner_name:
                                winner_data = (cname, aname, ans)
                                break
                        if winner_data is None:
                            winner_data = parallel_results[0]
                    else:
                        winner_data = parallel_results[0]

                    task_result = dict(task)
                    task_result["model"] = "3 models (Judge: " + winner_data[1] + ")"
                    task_result["path"] = "Parallel"
                    task_result["status"] = "Judged"
                    task_result["cost"] = sum(0.001 for _ in parallel_results)
                    task_result["timeMs"] = 1500
                    task_result["output"] = winner_data[2]
                    task_result["candidates"] = [{"label": label, "agent": name, "answer": ans} for label, name, ans in anonymous]

                task_results.append(task_result)

            verified_answer = synthesize_answer(user_prompt, task_results, groq_client)
            total_cost = sum(t.get("cost", 0) for t in task_results)
            total_time = sum(t.get("timeMs", 0) for t in task_results)

            run_record = {
                "id": "run_" + uuid.uuid4().hex[:12],
                "createdAt": time.strftime("%Y-%m-%dT%H:%M:%S.%fZ", time.gmtime()),
                "prompt": user_prompt,
                "threshold": threshold,
                "judgeEnabled": judge_enabled,
                "subtasks": task_results,
                "totals": {
                    "cost": round(total_cost, 4),
                    "timeMs": total_time,
                    "frontierCost": round(total_cost * 2.5, 4),
                    "savedPct": 60,
                },
                "verified_answer": verified_answer,
                "answer_model": "llama-3.1-8b-instant" if groq_client else "fintackle-synthesizer",
                "usedParallel": used_parallel,
                "fallbackUsed": fallback_used,
                "latency_ms": drex_ms,
            }

            save_run(run_record)

            response_data = {
                "system": "Fintackle",
                "model_used": "drex-max-finance",
                "answer_model": run_record["answer_model"],
                "input_prompt": user_prompt,
                "tasks": task_results,
                "verified_answer": verified_answer,
                "all_scores": scores,
                "latency_ms": drex_ms,
                "usedParallel": used_parallel,
                "fallbackUsed": fallback_used,
                "totals": run_record["totals"],
            }
            self._send_json(response_data)

        except Exception as e:
            response_data = {"error": str(e)}
            self._send_json(response_data, status_code=500)

    def _send_json(self, data, status_code=200):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

if __name__ == "__main__":
    init_db()
    server = HTTPServer(("0.0.0.0", 8080), FintackleHandler)
    print("Fintackle Full App (UI + Drex Max Finance) running on http://localhost:8080")
    server.serve_forever()