# ============================================================
# runner.py — Runs the student's prompt on a level's sample input
# via OpenRouter
# ============================================================
import openai
import os
import time
import json

# ── Model list (verified free on OpenRouter, June 2026) ──────────────────────
# Primary picks — stable, general-purpose, good instruction following
FREE_MODELS = [
    "meta-llama/llama-3.3-70b-instruct:free",   # strong general model
    "meta-llama/llama-4-scout:free",             # fast, low-latency
    "meta-llama/llama-4-maverick:free",          # longer context
    "google/gemma-3-27b-it:free",               # Google, solid quality
    "deepseek/deepseek-r1:free",                # strong reasoning
    "openrouter/free",                           # auto-selects any available free model (fallback)
]

# Default model for running student prompts
DEFAULT_RUNNER_MODEL = FREE_MODELS[0]


def run_prompt(api_key, prompt_text, input_text, model=DEFAULT_RUNNER_MODEL, max_retries=3):
    """Call OpenRouter with the student's prompt + sample input, return the response text.
    Retries on 429 rate limits with exponential backoff.
    Falls back through FREE_MODELS list if a model is unavailable (404/529).
    """
    combined = f"{prompt_text}\n\n{input_text}"

    # Build the list of models to try: requested model first, then fallbacks
    models_to_try = [model]
    for m in FREE_MODELS:
        if m not in models_to_try:
            models_to_try.append(m)

    for model_id in models_to_try:
        for attempt in range(max_retries):
            try:
                client = openai.OpenAI(
                    api_key=api_key,
                    base_url="https://openrouter.ai/api/v1"
                )
                response = client.chat.completions.create(
                    model=model_id,
                    messages=[
                        {"role": "user", "content": combined}
                    ],
                    temperature=0.3,
                    max_tokens=1000,
                    extra_headers={
                        "HTTP-Referer": "https://promptdoctor.app",
                        "X-Title": "Prompt Doctor"
                    }
                )
                return response.choices[0].message.content

            except Exception as e:
                error_str = str(e)

                # 404 — model doesn't exist; skip to next model immediately
                if "404" in error_str:
                    break

                # 429 — rate limited; back off and retry same model
                if "429" in error_str:
                    retry_after = 5 * (attempt + 1)
                    try:
                        error_json_str = error_str[error_str.index("{"):error_str.rindex("}")+1]
                        error_data = json.loads(error_json_str)
                        metadata = error_data.get("error", {}).get("metadata", {})
                        raw_retry = metadata.get("retry_after_seconds_raw") or metadata.get("retry_after_seconds")
                        if raw_retry:
                            retry_after = int(raw_retry) + 1
                    except (ValueError, KeyError):
                        pass

                    if attempt < max_retries - 1:
                        time.sleep(retry_after)
                        continue

                # Non-retryable or exhausted retries for this model
                if attempt == max_retries - 1:
                    break  # try next model

    return "[API Error: All models exhausted or unavailable. Check your OpenRouter API key and try again.]"