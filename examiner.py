# ============================================================
# examiner.py — The LLM-based prompt grader
# ============================================================
import json
import openai
import re
import time

# Use a strong free model for grading (needs good instruction following)
# llama-3.3-70b is the most reliable free model for structured JSON output
EXAMINER_MODEL = "meta-llama/llama-3.3-70b-instruct:free"
EXAMINER_FALLBACK = "openrouter/free"  # auto-pick any free model if primary is rate-limited


def build_examiner_prompt(level_num, principles, student_prompt, model_output):
    """Build the examiner system prompt + user message for grading."""

    principles_text = "\n".join(f"- {p}" for p in principles)

    system = f"""You are the Examiner: a strict but fair prompt-engineering assessor.

Grade STUDENT_PROMPT for LEVEL {level_num}. Judge ONLY these principles:

{principles_text}

Obey these rules:
1. Judge against the principles in your OWN words — be specific.
2. For each failed principle, quote the exact weak phrase (or name what's missing).
3. Ask ONE pointed question that leads to the fix.
4. NEVER write, rewrite, or give an example of a corrected prompt. Diagnose only.
5. Reason step by step, THEN output ONLY the JSON verdict.

You will also be given the MODEL_OUTPUT — the result of running the student's prompt. Use it as evidence for your grading.

Return ONLY valid JSON — no markdown fences, no extra text before or after. Use this exact schema:
{{
  "level": {level_num},
  "principles": [
    {{
      "name": "principle_key",
      "pass": true or false,
      "weakness": "description of what's missing or wrong, or null if passed",
      "question": "one pointed question to guide the fix, or null if passed"
    }}
  ],
  "ran_ok": true,
  "verdict": "pass" or "revise"
}}"""

    user = f"""STUDENT_PROMPT:
{student_prompt}

MODEL_OUTPUT:
{model_output}"""

    return system, user


def parse_examiner_response(response_text):
    """Parse the examiner's JSON verdict from the response, handling markdown wrapping."""
    # Strip markdown code fences if present
    json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', response_text)
    if json_match:
        response_text = json_match.group(1)

    # Extract the first JSON object found
    brace_start = response_text.find('{')
    brace_end = response_text.rfind('}')
    if brace_start >= 0 and brace_end > brace_start:
        response_text = response_text[brace_start:brace_end + 1]

    try:
        return json.loads(response_text.strip())
    except json.JSONDecodeError:
        return {
            "level": 0,
            "principles": [],
            "ran_ok": False,
            "verdict": "revise"
        }


def _call_examiner(api_key, model, system, user, max_retries):
    """Internal: call one model with retry on 429. Returns (raw_text, error_str_or_None)."""
    for attempt in range(max_retries):
        try:
            client = openai.OpenAI(
                api_key=api_key,
                base_url="https://openrouter.ai/api/v1"
            )
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                temperature=0.2,
                max_tokens=1500,
                extra_headers={
                    "HTTP-Referer": "https://promptdoctor.app",
                    "X-Title": "Prompt Doctor"
                }
            )
            return response.choices[0].message.content, None

        except Exception as e:
            error_str = str(e)

            # 404 — model gone, try fallback immediately
            if "404" in error_str:
                return None, f"404: model not found ({model})"

            # 429 — rate limit, back off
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

            return None, error_str

    return None, "Max retries exceeded"


def grade_prompt(api_key, level_num, principles, student_prompt, model_output, max_retries=3):
    """Grade a student prompt using the LLM examiner.
    Adds a short delay before calling to avoid back-to-back 429s after run_prompt.

    Returns: (verdict_dict, raw_examiner_output)
    """
    # Small pause so we don't immediately hit rate limits after run_prompt
    time.sleep(2)

    system, user = build_examiner_prompt(level_num, principles, student_prompt, model_output)

    # Try primary examiner model, then fall back to openrouter/free
    for model_id in [EXAMINER_MODEL, EXAMINER_FALLBACK]:
        raw, err = _call_examiner(api_key, model_id, system, user, max_retries)
        if raw:
            verdict = parse_examiner_response(raw)
            return verdict, raw
        # If 404 or rate-limit exhausted, try next model

    # Both models failed — return a user-friendly error verdict
    principle_labels = [p.replace(" ", "_").lower()[:20] for p in principles]
    return {
        "level": level_num,
        "principles": [
            {
                "name": label,
                "pass": False,
                "weakness": "Examiner unavailable — OpenRouter rate limit hit. Wait 30 seconds and resubmit.",
                "question": "Did you wait before resubmitting?"
            }
            for label in principle_labels
        ],
        "ran_ok": False,
        "verdict": "revise"
    }, f"[Examiner Error: {err}]"


def generate_verdict_display(verdict_dict, model_output):
    """Generate markdown display text from the verdict dict."""
    lines = []
    lines.append("## 📋 Verdict")
    lines.append("")

    verdict = verdict_dict.get("verdict", "revise")
    principles = verdict_dict.get("principles", [])

    lines.append("### Per-Principle Score")
    lines.append("")

    all_pass = True
    for p in principles:
        passed = p.get("pass", False)
        icon = "✓" if passed else "✗"
        name = p.get("name", "unknown").replace("_", " ").title()
        lines.append(f"- **{icon} {name}**")
        if not passed:
            all_pass = False
            weakness = p.get("weakness")
            question = p.get("question")
            if weakness:
                lines.append(f"  - *Weakness:* {weakness}")
            if question:
                lines.append(f"  - *Question:* {question}")

    lines.append("")
    if all_pass and verdict == "pass":
        lines.append("### ✅ PASSED")
        lines.append("All criteria met! You've cleared this level.")
    else:
        lines.append("### ❌ NEEDS WORK")

    lines.append("")
    lines.append("### Model Output")
    lines.append("")

    if not model_output:
        safe_output = "No model output was returned."
    else:
        # Sanitize: remove stray </div> tags that would break the parent HTML wrapper
        safe_output = str(model_output).replace("</div>", "")

    lines.append(f"```\n{safe_output}\n```")

    return "\n".join(lines), all_pass