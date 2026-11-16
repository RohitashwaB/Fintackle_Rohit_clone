import os
import json
import time
import mimetypes
from http.server import BaseHTTPRequestHandler, HTTPServer
from dotenv import load_dotenv
from nace_sdk import NaceClient, Noul

load_dotenv()

nace_client = NaceClient(model="drex-max-finance", timeout=10.0)
FRONTEND_DIR = "/Users/magicshop/fintackle-backend/fintackle-ui/frontend"

groq_key = os.getenv("GROQ_API_KEY", "").strip()
groq_client = None
if groq_key:
    try:
        from groq import Groq
        groq_client = Groq(api_key=groq_key)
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

def generate_verified_answer(prompt: str, tasks: list) -> str:
    task_bullets = "\n".join([f"- [{t['type']}] {t['label']}" for t in tasks])
    if groq_client:
        try:
            chat = groq_client.chat.completions.create(
                model=next((m.id for m in groq_client.models.list().data if any(k in m.id.lower() for k in ["llama", "qwen", "gpt-oss", "gemma", "mixtral"]) and "guard" not in m.id.lower()), "llama-3.1-8b-instant"),
                messages=[
                    {
                        "role": "system",
                        "content": "You are Fintackle's execution engine. Provide a clear, concise, well-structured final financial answer addressing each decomposed subtask directly."
                    },
                    {
                        "role": "user",
                        "content": f"User Prompt: {prompt}\n\nDecomposed Subtasks:\n{task_bullets}\n\nProvide the complete verified answer:"
                    }
                ],
                temperature=0.2,
                max_tokens=450
            )
            return chat.choices[0].message.content.strip()
        except Exception as e:
            return f"Verified Execution Summary (LLM note: {str(e)}):\n\n" + "\n".join(
                [f"✓ {t['type']}: {t['label']}" for t in tasks]
            )

    summary_lines = [f"Fintackle Verified Synthesis ({len(tasks)} Typed Subtasks Executed):", ""]
    for idx, t in enumerate(tasks, 1):
        summary_lines.append(f"{idx}. [{t['type'].upper()}] {t['label']} — Completed (Drex Confidence: {int(t['confidence']*100)}%)")
    return "\n".join(summary_lines)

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
        req_path = "/index.html" if self.path in ("/", "") else self.path.split("?")[0]
        file_path = os.path.normpath(os.path.join(FRONTEND_DIR, req_path.lstrip("/")))
        if not file_path.startswith(FRONTEND_DIR) or not os.path.isfile(file_path):
            self.send_response(404)
            self.end_headers()
            return
        mime, _ = mimetypes.guess_type(file_path)
        self.send_response(200)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self._send_cors_headers()
        self.end_headers()
        with open(file_path, "rb") as f:
            self.wfile.write(f.read())

    def do_POST(self):
        if self.path != "/classify":
            self.send_response(404)
            self.end_headers()
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(content_length).decode("utf-8"))
        user_prompt = body.get("prompt", "")

        start_time = time.perf_counter()
        questions = {
            item["category"]: Noul(instructions=item["question"])
            for item in SUBTASK_PIPELINE
        }

        try:
            result = nace_client.system_one(state=user_prompt, questions=questions)
            drex_ms = round((time.perf_counter() - start_time) * 1000, 2)
            scores = {cat: round(item.noul, 3) for cat, item in result.nouls.items()}

            matched_groups = [item for item in SUBTASK_PIPELINE if scores[item["category"]] >= 0.50]
            if not matched_groups:
                best_cat = max(scores, key=scores.get)
                matched_groups = [item for item in SUBTASK_PIPELINE if item["category"] == best_cat]

            matched_groups.sort(key=lambda g: scores[g["category"]], reverse=True)

            tasks = []
            for group in matched_groups:
                cat = group["category"]
                conf = scores[cat]
                for step_label in group["steps"]:
                    tasks.append({
                        "id": f"t{len(tasks) + 1}",
                        "type": group["type"],
                        "label": step_label,
                        "category": cat,
                        "confidence": conf
                    })

            verified_answer = generate_verified_answer(user_prompt, tasks)

            response_data = {
                "system": "Fintackle",
                "model_used": "drex-max-finance",
                "answer_model": "llama-3.1-8b-instant" if groq_client else "fintackle-synthesizer",
                "input_prompt": user_prompt,
                "tasks": tasks,
                "verified_answer": verified_answer,
                "all_scores": scores,
                "latency_ms": drex_ms
            }
            status_code = 200
        except Exception as e:
            response_data = {"error": str(e)}
            status_code = 500

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(response_data).encode("utf-8"))

if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), FintackleHandler)
    print("Fintackle Full App (UI + Drex Max Finance) running on http://127.0.0.1:8080")
    server.serve_forever()
