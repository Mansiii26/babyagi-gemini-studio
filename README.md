# BabyAGI-asi Autonomous Studio (Gemini Powered)

**Live Public Demo:** [https://babyagi-gemini-studio.onrender.com](https://babyagi-gemini-studio.onrender.com)


An end-to-end **multi-agent autonomous AI web application** built with **Python, Google Gemini API, FastAPI, Server-Sent Events (SSE), and Docker**.

Unlike passive chatbots that only output text, **BabyAGI-asi Autonomous Studio** takes a high-level user objective, decomposes it into a dynamic task queue, writes and executes real Python scripts, self-heals runtime errors, and delivers downloadable output files (`.csv`, `.txt`, `.json`) through a live browser dashboard.

---

## Multi-Agent Architecture

1. **ExecutionAgent (The Worker):** Breaks down the active task and dynamically generates executable Python functions (`def action(self)`).
2. **ChangePropagationAgent (The Manager):** Inspects state changes and newly created files after execution, updating the task queue for subsequent steps.
3. **FixAgent (Self-Healing Debugger):** Automatically catches runtime exceptions and Python tracebacks, rewrites broken code, and retries execution without human intervention.
4. **MemoryAgent (Few-Shot Recall):** Matches historical one-shot patterns and maintains working memory across multi-step autonomous loops.

---

## Key Real-World Use Cases

* **On-Demand Synthetic ML Dataset Generation:** Describe any schema and row count in plain English (e.g., customer churn or fraud detection data) to generate ready-to-train `.csv` or `.json` datasets.
* **Algorithm & Code Benchmarking:** Automatically generate test arrays, benchmark sorting/search algorithms, and export execution timing reports.
* **Financial & Statistical Simulations:** Run multi-year compound interest or business scenario projections into formatted tables.
* **Zero-Debugging Prototyping:** Built-in self-correction loop catches syntax or runtime errors and patches them automatically.

---

## Tech Stack

* **LLM & SDK:** Google Gemini API (`google-genai` SDK with exponential backoff retries & automatic model fallback)
* **Backend:** FastAPI, Uvicorn, Python `threading` & `queue` for non-blocking `stdout` capture, Server-Sent Events (SSE)
* **Frontend:** Jinja2 Templates, Vanilla JS, Responsive Dark-Mode CSS
* **Deployment:** Docker (Non-root container) on Render

---

## Quick Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd babyagi-gemini-studio
   ```

2. **Create a virtual environment & install dependencies:**
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file in the root folder:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

4. **Run the FastAPI web server:**
   ```bash
   uvicorn app:app --host 127.0.0.1 --port 7860 --reload
   ```
   Open `http://127.0.0.1:7860` in your browser.
