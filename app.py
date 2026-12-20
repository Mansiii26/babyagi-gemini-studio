import sys
import os
import json
import queue
import threading
import re
import importlib
from collections import deque

try:
    fastapi = importlib.import_module("fastapi")
except ModuleNotFoundError as exc:
    raise RuntimeError(
        "FastAPI is required. Install project dependencies with `pip install -r requirements.txt`."
    ) from exc

FastAPI = fastapi.FastAPI
Request = fastapi.Request

try:
    fastapi_staticfiles = importlib.import_module("fastapi.staticfiles")
except ModuleNotFoundError as exc:
    raise RuntimeError(
        "FastAPI static file support is required. Install project dependencies with `pip install -r requirements.txt`."
    ) from exc

StaticFiles = fastapi_staticfiles.StaticFiles

try:
    fastapi_responses = importlib.import_module("fastapi.responses")
except ModuleNotFoundError as exc:
    raise RuntimeError(
        "FastAPI response support is required. Install project dependencies with `pip install -r requirements.txt`."
    ) from exc

HTMLResponse = fastapi_responses.HTMLResponse
StreamingResponse = fastapi_responses.StreamingResponse
FileResponse = fastapi_responses.FileResponse

try:
    fastapi_templating = importlib.import_module("fastapi.templating")
except ModuleNotFoundError as exc:
    raise RuntimeError(
        "Jinja2 support is required. Install project dependencies with `pip install -r requirements.txt`."
    ) from exc

Jinja2Templates = fastapi_templating.Jinja2Templates
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")
WORKSPACE_DIR = os.path.join(BASE_DIR, "workspace")
os.makedirs(WORKSPACE_DIR, exist_ok=True)

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
os.chdir(SRC_DIR)

import consts
from babyagi import AutonomousAgent
from utils.pinecone_utils import pinecone_init

app = FastAPI(title="BabyAGI-asi | Gemini Autonomous Agent")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

STATIC_DIR = os.path.join(BASE_DIR, "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


ANSI_ESCAPE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

def normalize_task(task, fallback_id=1):
    """Safely handles both dict tasks {'task_id': 1, 'task_name': '...'} and plain string tasks."""
    if isinstance(task, dict):
        return {
            "task_id": task.get("task_id", fallback_id),
            "task_name": task.get("task_name", str(task))
        }
    return {"task_id": fallback_id, "task_name": str(task)}

class QueueLogger:
    def __init__(self, log_queue: queue.Queue, original_stdout):
        self.log_queue = log_queue
        self.original_stdout = original_stdout

    def write(self, message):
        self.original_stdout.write(message)
        clean_msg = ANSI_ESCAPE.sub('', message).strip()
        if clean_msg:
            self.log_queue.put({"type": "log", "message": clean_msg})

    def flush(self):
        self.original_stdout.flush()

class RunRequest(BaseModel):
    objective: str
    initial_task: str = ""
    max_steps: int = 3
    api_key: str = ""

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    has_server_key = bool(os.getenv("GEMINI_API_KEY") or getattr(consts, "GEMINI_API_KEY", ""))
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"has_server_key": has_server_key}
    )

@app.get("/api/files/{filename}")
async def download_file(filename: str):
    safe_name = os.path.basename(filename)
    file_path = os.path.join(SRC_DIR, safe_name)
    if os.path.exists(file_path):
        return FileResponse(file_path, filename=safe_name)
    return {"error": "File not found"}

@app.post("/api/run")
async def run_agent(payload: RunRequest):
    log_queue = queue.Queue()

    if payload.api_key.strip():
        consts.GEMINI_API_KEY = payload.api_key.strip()
        import common_utils
        common_utils._client = None

    def agent_worker():
        original_stdout = sys.stdout
        sys.stdout = QueueLogger(log_queue, original_stdout)
        before_files = set(os.listdir(SRC_DIR))

        try:
            if not getattr(consts, "GEMINI_API_KEY", ""):
                log_queue.put({
                    "type": "error",
                    "message": "GEMINI_API_KEY is missing. Enter your key in Mission Control or set it in .env."
                })
                return

            log_queue.put({"type": "status", "message": f"Mission Started: {payload.objective}"})
            AI = AutonomousAgent(payload.objective)

            first_task = payload.initial_task.strip() or f"Plan and execute the first step to achieve: {payload.objective}"
            AI.task_list = deque([{"task_id": 1, "task_name": first_task}])

            if getattr(consts, "PINECONE_DB", False):
                pinecone_init(AI)

            step = 0
            max_steps = max(1, min(payload.max_steps, 6))

            while AI.task_list and step < max_steps:
                step += 1
                AI.task_list = deque(AI.task_list)
                raw_task = AI.task_list.popleft()
                task = normalize_task(raw_task, fallback_id=step)

                # Normalize any tasks ExecutionAgent added dynamically
                normalized_queue = [
                    normalize_task(t, fallback_id=step + idx + 1)
                    for idx, t in enumerate(AI.task_list)
                ]
                AI.task_list = deque(normalized_queue)

                log_queue.put({
                    "type": "task_start",
                    "step": step,
                    "max_steps": max_steps,
                    "current_task": f"#{task['task_id']} — {task['task_name']}",
                    "queue": [f"#{t['task_id']} — {t['task_name']}" for t in AI.task_list]
                })

                result = AI.execution_agent(task["task_name"], root=True)
                changes = AI.change_propagation_agent(result)

                # Re-normalize queue after execution_agent may have appended strings
                AI.task_list = deque([
                    normalize_task(t, fallback_id=step + idx + 1)
                    for idx, t in enumerate(AI.task_list)
                ])

                after_files = set(os.listdir(SRC_DIR))
                new_files = sorted([
                    f for f in (after_files - before_files)
                    if os.path.isfile(os.path.join(SRC_DIR, f)) and not f.endswith(".py")
                ])

                log_queue.put({
                    "type": "task_done",
                    "step": step,
                    "result": str(result),
                    "changes": str(changes),
                    "queue": [f"#{t['task_id']} — {t['task_name']}" for t in AI.task_list],
                    "files": new_files
                })

            log_queue.put({
                "type": "complete",
                "message": f"Autonomous loop completed cleanly in {step} step(s)."
            })

        except Exception as e:
            log_queue.put({"type": "error", "message": f"Agent Error: {str(e)}"})
        finally:
            sys.stdout = original_stdout
            log_queue.put(None)

    threading.Thread(target=agent_worker, daemon=True).start()

    def event_stream():
        while True:
            item = log_queue.get()
            if item is None:
                break
            yield f"data: {json.dumps(item)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")

if __name__ == "__main__":
    import importlib

    uvicorn = importlib.import_module("uvicorn")
    uvicorn.run("app:app", host="127.0.0.1", port=7860, reload=True)
