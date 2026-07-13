# import streamlit as st
# import os
# from dotenv import load_dotenv

# from levels import DOMAINS
# from runner import run_prompt, FREE_MODELS, DEFAULT_RUNNER_MODEL
# from examiner import grade_prompt, generate_verdict_display

# # Load environment variables from .env file
# load_dotenv()

# # ============================================================
# # Configuration
# # ============================================================
# st.set_page_config(page_title="Prompt Doctor", layout="wide")

# # ============================================================
# # Session State
# # ============================================================
# if "current_level" not in st.session_state:
#     st.session_state.current_level = 1
# if "current_domain" not in st.session_state:
#     st.session_state.current_domain = None
# if "domain_selected" not in st.session_state:
#     st.session_state.domain_selected = False
# if "openai_api_key" not in st.session_state:
#     st.session_state.openai_api_key = os.getenv("OPENROUTER_API_KEY", "")
# if "results_history" not in st.session_state:
#     st.session_state.results_history = {}
# if "passed_levels" not in st.session_state:
#     st.session_state.passed_levels = {}
# if "model_output" not in st.session_state:
#     st.session_state.model_output = ""
# if "verdict" not in st.session_state:
#     st.session_state.verdict = ""
# if "show_verdict" not in st.session_state:
#     st.session_state.show_verdict = False
# if "last_prompt" not in st.session_state:
#     st.session_state.last_prompt = ""
# if "selected_model" not in st.session_state:
#     st.session_state.selected_model = DEFAULT_RUNNER_MODEL
# if "model_list" not in st.session_state:
#     # Verified free models on OpenRouter as of June 2026
#     st.session_state.model_list = FREE_MODELS

# # ============================================================
# # UI - Left Panel (Input)
# # ============================================================

# st.title("🩺 Prompt Doctor")
# st.markdown("---")

# col1, col2 = st.columns([1, 1])

# with col1:
#     st.header("📝 Your Prompt Lab")

#     if not st.session_state.openai_api_key:
#         st.warning("Add your OpenRouter API key to the .env file as OPENROUTER_API_KEY=your_key_here to begin.")

#     else:
#         # ── Model selector (shown at top of lab) ────────────────────────────
#         with st.expander("⚙️ Model Settings", expanded=False):
#             st.caption("All models below are free on OpenRouter. If one fails, the app auto-falls back to the next.")
#             selected = st.selectbox(
#                 "Runner model (used to run your prompt):",
#                 options=st.session_state.model_list,
#                 index=st.session_state.model_list.index(st.session_state.selected_model)
#                       if st.session_state.selected_model in st.session_state.model_list else 0,
#                 key="model_selector"
#             )
#             st.session_state.selected_model = selected

#         # Domain selection
#         if not st.session_state.domain_selected:
#             st.subheader("1. Pick Your Domain")

#             for name, info in DOMAINS.items():
#                 if st.button(f"**{name}**", key=f"domain_{name}", use_container_width=True):
#                     st.session_state.current_domain = name
#                     st.session_state.current_level = 1
#                     st.session_state.passed_levels[name] = set()
#                     st.session_state.results_history[name] = {}
#                     st.session_state.show_verdict = False
#                     st.session_state.domain_selected = True
#                     st.rerun()

#         else:
#             domain = st.session_state.current_domain
#             level = st.session_state.current_level
#             task = DOMAINS[domain]["tasks"][level]

#             # Navigation
#             col_back, col_domain, col_level = st.columns([1, 2, 1])
#             with col_domain:
#                 if st.button("← Change Domain", use_container_width=True):
#                     st.session_state.domain_selected = False
#                     st.rerun()

#             # Level progress
#             st.subheader(f"Level {level}: {task['name']}")
#             st.markdown(f"**Principle:** {task['principle']}")

#             # Progress bar for levels
#             passed_in_domain = len(st.session_state.passed_levels.get(domain, set()))
#             total = 5
#             st.progress(passed_in_domain / total, text=f"{passed_in_domain}/{total} levels cleared")

#             st.markdown("---")

#             # Task description
#             st.markdown(f"### 🎯 Task")
#             st.markdown(task["task"])

#             # Sample input
#             sample_input = task["sample_input"]
#             with st.expander("📄 Sample Input"):
#                 st.text(sample_input)

#             st.markdown("---")

#             # Prompt input
#             st.markdown("### ✍️ Your Prompt")
#             st.markdown("Write your prompt below. The examiner will grade it.")

#             prompt_text = st.text_area(
#                 "",
#                 height=200,
#                 placeholder="Write your prompt here...",
#                 key="prompt_input",
#                 value=st.session_state.last_prompt if st.session_state.last_prompt else ""
#             )

#             col_submit, col_reset = st.columns([3, 1])
#             with col_submit:
#                 submit_btn = st.button("🚀 Submit Prompt", use_container_width=True, type="primary")
#             with col_reset:
#                 if st.button("Clear", use_container_width=True):
#                     st.session_state.last_prompt = ""
#                     st.session_state.show_verdict = False
#                     st.rerun()

#             if submit_btn and prompt_text.strip():
#                 st.session_state.last_prompt = prompt_text

#                 with st.spinner("Running your prompt… (this may take ~10 seconds)"):
#                     api_key = st.session_state.openai_api_key
#                     model = st.session_state.selected_model

#                     # Step 1: Run the student's prompt on the sample input
#                     model_output = run_prompt(api_key, prompt_text, sample_input, model)
#                     st.session_state.model_output = model_output

#                     # Step 2: Grade it using the LLM examiner (has built-in 2s delay)
#                     verdict_dict, raw_examiner = grade_prompt(
#                         api_key, level, task["principles"], prompt_text, model_output
#                     )

#                     # Step 3: Generate display verdict
#                     verdict, passed = generate_verdict_display(verdict_dict, model_output)
#                     st.session_state.verdict = verdict
#                     st.session_state.show_verdict = True

#                     # If passed, record it
#                     if passed:
#                         passed_set = st.session_state.passed_levels.get(domain, set())
#                         passed_set.add(level)
#                         st.session_state.passed_levels[domain] = passed_set

#                         history = st.session_state.results_history.get(domain, {})
#                         history[level] = {
#                             "prompt": prompt_text,
#                             "verdict": verdict,
#                             "passed": True
#                         }
#                         st.session_state.results_history[domain] = history

#                 st.rerun()

#             # Show verdict if available
#             if st.session_state.show_verdict and st.session_state.verdict:
#                 st.markdown("---")
#                 verdict_text = st.session_state.verdict
#                 is_passed = "✅ PASSED" in verdict_text

#                 if is_passed:
#                     if level < 5:
#                         st.success("🎉 Level passed!")
#                         if st.button(f"Advance to Level {level + 1}", use_container_width=True, type="primary"):
#                             st.session_state.current_level = level + 1
#                             st.session_state.show_verdict = False
#                             st.session_state.last_prompt = ""
#                             st.session_state.model_output = ""
#                             st.session_state.verdict = ""
#                             st.rerun()
#                     else:
#                         st.balloons()
#                         st.success("🏆 Congratulations! You've completed all 5 levels!")
#                 else:
#                     st.warning("Keep refining your prompt. You can do it!")

# # ============================================================
# # UI - Right Panel (Output / Verdict)
# # ============================================================

# with col2:
#     if not st.session_state.openai_api_key:
#         st.info("🔑 Add your OpenRouter API key to .env to begin.")

#         st.markdown("---")
#         st.markdown("""
#         ## 🩺 What is Prompt Doctor?

#         Every prompt tutorial shows you a **good** prompt.
#         **Prompt Doctor** makes you **write one** — then grades it against proven principles.

#         ### How it works:
#         1. **Pick a domain** — Healthcare, Legal, Customer Support, or your own project
#         2. **Read the level's task** — Each level demands a new technique
#         3. **Write a prompt** — Your words, no templates
#         4. **Get graded** — Per-principle ✓/✗ with pointed feedback
#         5. **Revise & resubmit** — Tighten until you pass
#         6. **Advance** — Same task, harder, new technique required

#         ### The 5-Level Ladder:
#         | Level | Skill | You pass when... |
#         |-------|-------|-----------------|
#         | 1 Basic | Role + Complete Instruction | Response is on-task and correct |
#         | 2 Structured | Output Format / Schema | Output is valid JSON |
#         | 3 Few-shot | Worked Examples | Examples make the model nail tricky cases |
#         | 4 Reasoning | Chain-of-Thought | Multi-step task comes out right |
#         | 5 Robust | Defensive Constraints | Messy/adversarial input is survived |

#         ### The One Rule:
#         The examiner **diagnoses** — it never writes your prompt for you.
#         """)

#     elif st.session_state.domain_selected:
#         st.header("🔍 Examiner's Verdict")

#         if st.session_state.show_verdict and st.session_state.verdict:
#             st.markdown(st.session_state.verdict)
#         else:
#             st.info("Submit a prompt on the left to see the examiner's verdict here.")

#             domain = st.session_state.current_domain
#             level = st.session_state.current_level
#             task = DOMAINS[domain]["tasks"][level]

#             st.markdown("---")
#             st.markdown(f"### 📚 Level {level} Principles")
#             for i, principle in enumerate(task["principles"], 1):
#                 st.markdown(f"{i}. {principle}")

#             passed = st.session_state.passed_levels.get(domain, set())
#             if passed:
#                 st.markdown("---")
#                 st.markdown("### ✅ Cleared Levels")
#                 for lvl in sorted(passed):
#                     lvl_name = DOMAINS[domain]["tasks"][lvl]["name"]
#                     st.markdown(f"- Level {lvl}: {lvl_name}")

#     else:
#         st.header("🔍 Examiner's Verdict")
#         st.info("Select a domain on the left to begin.")

#         st.markdown("---")
#         st.markdown("### 🎯 Available Domains")
#         for name, info in DOMAINS.items():
#             st.markdown(f"**{name}**")
#             st.markdown(f"{info['description']}")
#             st.markdown("")

# # ============================================================
# # Footer
# # ============================================================
# st.markdown("---")
# st.markdown(
#     "<div style='text-align: center; color: gray; font-size: 0.8em;'>"
#     "Prompt Doctor — Your prompt training ground. No cures handed out, only diagnoses."
#     "</div>",
#     unsafe_allow_html=True
# )


import streamlit as st
import os
from dotenv import load_dotenv

from levels import DOMAINS
from runner import run_prompt, FREE_MODELS, DEFAULT_RUNNER_MODEL
from examiner import grade_prompt, generate_verdict_display

# Load environment variables from .env file
load_dotenv()

# ============================================================
# Configuration
# ============================================================
st.set_page_config(page_title="Prompt Doctor", page_icon="🩺", layout="wide")

# ============================================================
# Global Styling
# ============================================================
st.markdown("""
<style>
    /* ---------- Base ---------- */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMarkdown"] {
        font-family: "Inter", "Source Sans Pro", -apple-system, BlinkMacSystemFont, sans-serif;
    }
    [data-testid="stAppViewContainer"] {
        background-color: #fafafa;
        color: #0f172a;
    }
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] h4,
    [data-testid="stAppViewContainer"] h5,
    [data-testid="stAppViewContainer"] h6,
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] span,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] li,
    [data-testid="stMarkdownContainer"] {
        color: #0f172a !important;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div {
        color: #0f172a !important;
    }
    [data-testid="stMainBlockContainer"] {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    /* ---------- Header ---------- */
    .pd-hero {
        padding: 1.4rem 1.8rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #0f766e 0%, #0891b2 100%);
        color: #ffffff;
        margin-bottom: 1.6rem;
        box-shadow: 0 4px 18px rgba(8, 145, 178, 0.25);
    }
    [data-testid="stAppViewContainer"] .pd-hero,
    [data-testid="stAppViewContainer"] .pd-hero * {
        color: #ffffff !important;
    }
    [data-testid="stAppViewContainer"] .pd-hero h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #ffffff !important;
    }
    .pd-hero p {
        margin: 0.35rem 0 0 0;
        font-size: 0.98rem;
        opacity: 0.92;
    }

    /* ---------- Section headers ---------- */
    .pd-section-label {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #0891b2;
        background: #ecfeff;
        border: 1px solid #a5f3fc;
        border-radius: 999px;
        padding: 0.18rem 0.7rem;
        margin-bottom: 0.4rem;
    }

    /* ---------- Cards ---------- */
    .pd-card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .pd-task-card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-left: 4px solid #0891b2;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
    }
    .pd-principle-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 0.85rem 1.1rem;
        margin-bottom: 1rem;
    }

    /* ---------- Badges ---------- */
    .pd-badge {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        margin-right: 0.4rem;
    }
    .pd-badge-level {
        background: #eef2ff;
        color: #4338ca;
        border: 1px solid #c7d2fe;
    }

    /* ---------- Buttons ---------- */
    [data-testid="stBaseButton-secondary"],
    [data-testid="stBaseButton-secondary"] p,
    [data-testid="stBaseButton-secondary"] span {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.15s ease-in-out;
    }
    [data-testid="stBaseButton-secondary"]:hover,
    [data-testid="stBaseButton-secondary"]:hover p,
    [data-testid="stBaseButton-secondary"]:hover span {
        border-color: #0891b2 !important;
        color: #0891b2 !important;
    }
    [data-testid="stBaseButton-primary"],
    [data-testid="stBaseButton-primary"] p,
    [data-testid="stBaseButton-primary"] span {
        background: linear-gradient(135deg, #0f766e 0%, #0891b2 100%) !important;
        border: none !important;
        color: #ffffff !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    [data-testid="stBaseButton-primary"]:hover,
    [data-testid="stBaseButton-primary"]:hover p,
    [data-testid="stBaseButton-primary"]:hover span {
        opacity: 0.92;
        color: #ffffff !important;
    }

    /* ---------- Code / Output (wrap model output) ---------- */
    pre, code {
        white-space: pre-wrap !important;
        word-wrap: break-word !important;
        overflow-wrap: break-word !important;
    }
    pre {
        background: #f1f5f9;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-size: 0.88rem;
        line-height: 1.5;
    }

    /* ---------- Misc ---------- */
    .pd-footer {
        text-align: center;
        color: #94a3b8;
        font-size: 0.82rem;
        padding-top: 0.6rem;
    }
    hr {
        margin: 1.1rem 0;
        border-color: #e5e7eb !important;
    }
    .pd-domain-desc {
        color: #64748b;
        font-size: 0.88rem;
        margin: 0.1rem 0 0.9rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# Session State
# ============================================================
if "current_level" not in st.session_state:
    st.session_state.current_level = 1
if "current_domain" not in st.session_state:
    st.session_state.current_domain = None
if "domain_selected" not in st.session_state:
    st.session_state.domain_selected = False
if "openai_api_key" not in st.session_state:
    st.session_state.openai_api_key = os.getenv("OPENROUTER_API_KEY", "")
if "results_history" not in st.session_state:
    st.session_state.results_history = {}
if "passed_levels" not in st.session_state:
    st.session_state.passed_levels = {}
if "model_output" not in st.session_state:
    st.session_state.model_output = ""
if "verdict" not in st.session_state:
    st.session_state.verdict = ""
if "show_verdict" not in st.session_state:
    st.session_state.show_verdict = False
if "last_prompt" not in st.session_state:
    st.session_state.last_prompt = ""
if "selected_model" not in st.session_state:
    st.session_state.selected_model = DEFAULT_RUNNER_MODEL
if "model_list" not in st.session_state:
    # Verified free models on OpenRouter as of June 2026
    st.session_state.model_list = FREE_MODELS

# ============================================================
# Header
# ============================================================
st.markdown("""
<div class="pd-hero">
    <h1>🩺 Prompt Doctor</h1>
    <p>Write the prompt yourself — the examiner diagnoses, it never prescribes.</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# UI - Left Panel (Input)
# ============================================================

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<span class="pd-section-label">Prompt Lab</span>', unsafe_allow_html=True)
    st.header("📝 Your Prompt Lab", anchor=False)

    if not st.session_state.openai_api_key:
        st.warning("Add your OpenRouter API key to the .env file as `OPENROUTER_API_KEY=your_key_here` to begin.")

    else:
        # ── Model selector (shown at top of lab) ────────────────────────────
        with st.expander("⚙️ Model Settings", expanded=False):
            st.caption("All models below are free on OpenRouter. If one fails, the app auto-falls back to the next.")
            selected = st.selectbox(
                "Runner model (used to run your prompt):",
                options=st.session_state.model_list,
                index=st.session_state.model_list.index(st.session_state.selected_model)
                      if st.session_state.selected_model in st.session_state.model_list else 0,
                key="model_selector"
            )
            st.session_state.selected_model = selected

        # Domain selection
        if not st.session_state.domain_selected:
            st.subheader("1. Pick Your Domain", anchor=False)
            st.caption("Every domain runs the same 5-level ladder, from a basic prompt to a fully robust one.")

            domain_names = list(DOMAINS.items())
            for row_start in range(0, len(domain_names), 2):
                row_pair = domain_names[row_start:row_start + 2]
                row_cols = st.columns(len(row_pair))
                for col, (name, info) in zip(row_cols, row_pair):
                    with col:
                        with st.container(border=True):
                            st.markdown(f"**{name}**")
                            if info.get("description"):
                                st.markdown(
                                    f'<div class="pd-domain-desc">{info["description"]}</div>',
                                    unsafe_allow_html=True
                                )
                            if st.button("Start →", key=f"domain_{name}", use_container_width=True):
                                st.session_state.current_domain = name
                                st.session_state.current_level = 1
                                st.session_state.passed_levels[name] = set()
                                st.session_state.results_history[name] = {}
                                st.session_state.show_verdict = False
                                st.session_state.domain_selected = True
                                st.rerun()

        else:
            domain = st.session_state.current_domain
            level = st.session_state.current_level
            task = DOMAINS[domain]["tasks"][level]

            # Navigation
            nav_left, nav_right = st.columns([2, 1])
            with nav_left:
                st.markdown(
                    f'<span class="pd-badge pd-badge-level">DOMAIN · {domain}</span>'
                    f'<span class="pd-badge pd-badge-level">LEVEL {level}/5</span>',
                    unsafe_allow_html=True
                )
            with nav_right:
                if st.button("← Change Domain", use_container_width=True):
                    st.session_state.domain_selected = False
                    st.rerun()

            # Level progress
            st.subheader(f"Level {level}: {task['name']}", anchor=False)
            st.markdown(f"**Principle:** {task['principle']}")

            # Progress bar for levels
            passed_in_domain = len(st.session_state.passed_levels.get(domain, set()))
            total = 5
            st.progress(passed_in_domain / total, text=f"{passed_in_domain}/{total} levels cleared")

            st.divider()

            # Task description
            st.markdown("##### 🎯 Task")
            st.markdown(f'<div class="pd-task-card">{task["task"]}</div>', unsafe_allow_html=True)

            # Sample input
            sample_input = task["sample_input"]
            with st.expander("📄 Sample Input"):
                st.text(sample_input)

            st.divider()

            # Prompt input
            st.markdown("##### ✍️ Your Prompt")
            st.caption("Write your prompt below. The examiner will grade it.")

            prompt_text = st.text_area(
                "",
                height=200,
                placeholder="Write your prompt here...",
                key="prompt_input",
                value=st.session_state.last_prompt if st.session_state.last_prompt else ""
            )

            col_submit, col_reset = st.columns([3, 1])
            with col_submit:
                submit_btn = st.button("🚀 Submit Prompt", use_container_width=True, type="primary")
            with col_reset:
                if st.button("🧹 Clear", use_container_width=True):
                    st.session_state.last_prompt = ""
                    st.session_state.show_verdict = False
                    st.rerun()

            if submit_btn and prompt_text.strip():
                st.session_state.last_prompt = prompt_text

                with st.spinner("Running your prompt… (this may take ~10 seconds)"):
                    api_key = st.session_state.openai_api_key
                    model = st.session_state.selected_model

                    # Step 1: Run the student's prompt on the sample input
                    model_output = run_prompt(api_key, prompt_text, sample_input, model)
                    st.session_state.model_output = model_output

                    # Step 2: Grade it using the LLM examiner (has built-in 2s delay)
                    verdict_dict, raw_examiner = grade_prompt(
                        api_key, level, task["principles"], prompt_text, model_output
                    )

                    # Step 3: Generate display verdict
                    verdict, passed = generate_verdict_display(verdict_dict, model_output)
                    st.session_state.verdict = verdict
                    st.session_state.show_verdict = True

                    # If passed, record it
                    if passed:
                        passed_set = st.session_state.passed_levels.get(domain, set())
                        passed_set.add(level)
                        st.session_state.passed_levels[domain] = passed_set

                        history = st.session_state.results_history.get(domain, {})
                        history[level] = {
                            "prompt": prompt_text,
                            "verdict": verdict,
                            "passed": True
                        }
                        st.session_state.results_history[domain] = history

                st.rerun()

            # Show verdict if available
            if st.session_state.show_verdict and st.session_state.verdict:
                st.divider()
                verdict_text = st.session_state.verdict
                is_passed = "✅ PASSED" in verdict_text

                if is_passed:
                    if level < 5:
                        st.success("🎉 Level passed!")
                        if st.button(f"Advance to Level {level + 1} →", use_container_width=True, type="primary"):
                            st.session_state.current_level = level + 1
                            st.session_state.show_verdict = False
                            st.session_state.last_prompt = ""
                            st.session_state.model_output = ""
                            st.session_state.verdict = ""
                            st.rerun()
                    else:
                        st.balloons()
                        st.success("🏆 Congratulations! You've completed all 5 levels!")
                else:
                    st.warning("Keep refining your prompt. You can do it!")

# ============================================================
# UI - Right Panel (Output / Verdict)
# ============================================================

with col2:
    if not st.session_state.openai_api_key:
        st.markdown('<span class="pd-section-label">Welcome</span>', unsafe_allow_html=True)
        st.info("🔑 Add your OpenRouter API key to .env to begin.")

        st.markdown("""
        ## 🩺 What is Prompt Doctor?

        Every prompt tutorial shows you a **good** prompt.
        **Prompt Doctor** makes you **write one** — then grades it against proven principles.

        ### How it works:
        1. **Pick a domain** — Healthcare, Legal, Customer Support, or your own project
        2. **Read the level's task** — Each level demands a new technique
        3. **Write a prompt** — Your words, no templates
        4. **Get graded** — Per-principle ✓/✗ with pointed feedback
        5. **Revise & resubmit** — Tighten until you pass
        6. **Advance** — Same task, harder, new technique required
        """)

        st.markdown("##### 🪜 The 5-Level Ladder")
        st.markdown("""
        | Level | Skill | You pass when... |
        |-------|-------|-----------------|
        | 1 Basic | Role + Complete Instruction | Response is on-task and correct |
        | 2 Structured | Output Format / Schema | Output is valid JSON |
        | 3 Few-shot | Worked Examples | Examples make the model nail tricky cases |
        | 4 Reasoning | Chain-of-Thought | Multi-step task comes out right |
        | 5 Robust | Defensive Constraints | Messy/adversarial input is survived |
        """)

        st.info("**The One Rule:** The examiner *diagnoses* — it never writes your prompt for you.")

    elif st.session_state.domain_selected:
        st.markdown('<span class="pd-section-label">Diagnosis</span>', unsafe_allow_html=True)
        st.header("🔍 Examiner's Verdict", anchor=False)

        if st.session_state.show_verdict and st.session_state.verdict:
            with st.container(border=True):
                st.markdown(st.session_state.verdict)
        else:
            st.info("Submit a prompt on the left to see the examiner's verdict here.")

            domain = st.session_state.current_domain
            level = st.session_state.current_level
            task = DOMAINS[domain]["tasks"][level]

            st.divider()
            st.markdown(f"##### 📚 Level {level} Principles")
            principle_lines = "".join(
                f"<div>✅ {i}. {principle}</div>" for i, principle in enumerate(task["principles"], 1)
            )
            st.markdown(f'<div class="pd-principle-card">{principle_lines}</div>', unsafe_allow_html=True)

            passed = st.session_state.passed_levels.get(domain, set())
            if passed:
                st.divider()
                st.markdown("##### ✅ Cleared Levels")
                for lvl in sorted(passed):
                    lvl_name = DOMAINS[domain]["tasks"][lvl]["name"]
                    st.markdown(f"- Level {lvl}: {lvl_name}")

    else:
        st.markdown('<span class="pd-section-label">Get Started</span>', unsafe_allow_html=True)
        st.header("🔍 Examiner's Verdict", anchor=False)
        st.info("Select a domain on the left to begin.")

        st.divider()
        st.markdown("##### 🎯 Available Domains")
        for name, info in DOMAINS.items():
            with st.container(border=True):
                st.markdown(f"**{name}**")
                st.markdown(f'<div class="pd-domain-desc">{info["description"]}</div>', unsafe_allow_html=True)

# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    "<div class='pd-footer'>"
    "Prompt Doctor — Your prompt training ground. No cures handed out, only diagnoses."
    "</div>",
    unsafe_allow_html=True
)