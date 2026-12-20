import json
import os
import time
from datetime import datetime
from google import genai
from google.genai import types
from google.genai import errors

try:
    from src import consts
except ImportError:
    import consts

_client = None


def get_client():
    global _client
    if not consts.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing. Set it in your .env file or Hugging Face Secrets.")
    if _client is None:
        _client = genai.Client(api_key=consts.GEMINI_API_KEY)
    return _client


def gemini_call(prompt, temperature=0.8, max_tokens=0, role="assistant", retries=4):
    system_instruction = (
        f"You are BabyAGI-asi, an Autonomous and Self-Improving LLM-based agent. "
        f"There are no users, just BabyAGI. Strictly follow your objective. "
        f"Today's date: {datetime.now().strftime('%d/%m/%Y')}. "
        f"When writing code you cannot write comments before or after the code, "
        f"neither you can wrap the codes in ``` code blocks. "
        f"Just write the code in the required language, if you need to add comments, "
        f"add inside the code, in the language comment format, if possible."
        if role == "assistant"
        else "You are BabyAGI-asi, you must strictly follow the user's instructions"
    )

    max_output_tokens = max_tokens if max_tokens > 0 else max(
        512, 8192 - count_tokens(prompt)
    )
    models_to_try = [
        consts.GEMINI_MODEL,
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
        "gemini-3-flash-preview",
    ]
    # Remove duplicates while preserving order
    models_to_try = list(dict.fromkeys(models_to_try))


    last_error = None
    for attempt in range(retries):
        model_name = models_to_try[min(attempt, len(models_to_try) - 1)]
        try:
            response = get_client().models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                ),
            )
            if not response.text:
                raise RuntimeError("Gemini returned no text for the prompt.")
            return response.text.strip()

        except (errors.ServerError, errors.APIError) as e:
            last_error = e
            wait_seconds = 2 ** attempt
            print(f"[Gemini API Warning] {model_name} busy ({e}). Retrying in {wait_seconds}s...")
            time.sleep(wait_seconds)

    raise RuntimeError(f"Gemini API failed after {retries} attempts: {last_error}")


def count_tokens(text):
    try:
        response = get_client().models.count_tokens(
            model=consts.GEMINI_MODEL,
            contents=str(text),
        )
        return response.total_tokens or len(str(text)) // 4
    except Exception:
        # Fast local fallback (~4 chars per token) if token endpoint hits a spike
        return len(str(text)) // 4


# Keep saved agent examples using the old name functional.
openai_call = gemini_call


def split_answer_and_cot(text):
    start_index = text.lower().index("answer:") + 7
    end_index = text.lower().rfind("note:")

    cot = text[:start_index]
    code = text[start_index:end_index if end_index != -1 else len(text)].replace("```", "")
    return [code, cot]


def get_oneshots():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    one_shots, p_one_shots = [], []

    def read_json_safe(filepath):
        for enc in ('utf-8', 'latin-1'):
            try:
                with open(filepath, 'r', encoding=enc) as f:
                    data = json.load(f)
                    return data if isinstance(data, list) else []
            except (UnicodeDecodeError, json.JSONDecodeError, OSError):
                continue
        return []

    one_shots_path = os.path.join(current_dir, 'memories', 'one-shots.json')
    p_one_shots_path = os.path.join(current_dir, 'memories', 'private-one-shots.json')

    if os.path.exists(one_shots_path):
        one_shots += read_json_safe(one_shots_path)

    if os.path.exists(p_one_shots_path):
        p_one_shots += read_json_safe(p_one_shots_path)

    return one_shots, p_one_shots
