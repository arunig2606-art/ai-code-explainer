"""
AI Code Explainer
------------------
A Streamlit app that uses an LLM (Anthropic Claude) to explain code in
beginner-friendly language: what it does, how it works, time/space
complexity, and important functions/variables.

Bonus features implemented:
  - Multi-language support (Python, C++, Java, JavaScript, and more)
  - "Improve this code" mode
  - "Generate an optimized version" mode
"""

import os
import json
import streamlit as st
from anthropic import Anthropic, APIError

# --------------------------------------------------------------------------
# Page config
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Code Explainer",
    page_icon="🧠",
    layout="wide",
)

MODEL = "claude-sonnet-4-5-20250929"

SUPPORTED_LANGUAGES = [
    "Auto-detect",
    "Python",
    "C++",
    "Java",
    "JavaScript",
    "TypeScript",
    "C",
    "Go",
    "Rust",
]

MODES = {
    "Explain": "explain",
    "Improve this code": "improve",
    "Generate optimized version": "optimize",
}

# --------------------------------------------------------------------------
# Prompt construction
# --------------------------------------------------------------------------
def build_prompt(code: str, language: str, mode: str) -> str:
    lang_hint = (
        f"The code is written in {language}."
        if language != "Auto-detect"
        else "Detect the programming language automatically."
    )

    if mode == "explain":
        return f"""You are a friendly programming tutor explaining code to a beginner.

{lang_hint}

Explain the following code. Respond ONLY with a valid JSON object (no markdown
fences, no extra commentary) with exactly these keys:
- "language": the detected/confirmed programming language
- "summary": a short 1-2 sentence beginner-friendly summary of what the code does
- "how_it_works": a step-by-step explanation of how the code works, written as
  a list of short strings (each string is one step)
- "time_complexity": the Big-O time complexity with a brief one-sentence reason
- "space_complexity": the Big-O space complexity with a brief one-sentence reason
- "important_elements": a list of objects, each with "name" and "purpose",
  covering the important functions/variables/classes in the code

Code:
```
{code}
```"""

    if mode == "improve":
        return f"""You are an expert code reviewer.

{lang_hint}

Review the following code and suggest concrete improvements (readability,
best practices, bug risks, edge cases, naming, structure). Respond ONLY with
a valid JSON object (no markdown fences) with exactly these keys:
- "language": the detected/confirmed programming language
- "issues": a list of short strings, each describing one issue or improvement
  opportunity
- "improved_code": the improved version of the full code as a single string
  (preserve behavior unless fixing an actual bug)
- "explanation": a short paragraph explaining the key changes made

Code:
```
{code}
```"""

    # optimize
    return f"""You are an expert in algorithmic optimization.

{lang_hint}

Analyze the following code and produce a more time/space-efficient version
where possible. Respond ONLY with a valid JSON object (no markdown fences)
with exactly these keys:
- "language": the detected/confirmed programming language
- "original_complexity": short string describing the original time & space complexity
- "optimized_complexity": short string describing the new time & space complexity
- "optimized_code": the optimized full code as a single string
- "explanation": a short paragraph explaining what was optimized and why it's faster/leaner

Code:
```
{code}
```"""


def call_llm(client: Anthropic, prompt: str) -> dict:
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(
        block.text for block in response.content if block.type == "text"
    ).strip()

    # Defensive cleanup in case the model wraps JSON in markdown fences
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    return json.loads(text)


# --------------------------------------------------------------------------
# UI
# --------------------------------------------------------------------------
st.title("🧠 AI Code Explainer")
st.caption(
    "Paste any code snippet and get a beginner-friendly breakdown, "
    "or ask the AI to improve or optimize it."
)

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        value=os.environ.get("ANTHROPIC_API_KEY", ""),
        help="Get a key at https://console.anthropic.com/. "
        "You can also set it as the ANTHROPIC_API_KEY environment variable "
        "so you don't have to paste it every time.",
    )
    language = st.selectbox("Language", SUPPORTED_LANGUAGES, index=0)
    mode_label = st.radio("What do you want to do?", list(MODES.keys()))
    mode = MODES[mode_label]
    st.divider()
    st.markdown(
        "**Tip:** Works with Python, C++, Java, JavaScript, TypeScript, "
        "C, Go, and Rust."
    )

code_input = st.text_area(
    "Paste your code here",
    height=320,
    placeholder="def add(a, b):\n    return a + b",
)

run = st.button("Run", type="primary", use_container_width=False)

if run:
    if not api_key:
        st.error("Please enter your Anthropic API key in the sidebar.")
    elif not code_input.strip():
        st.warning("Please paste some code first.")
    else:
        client = Anthropic(api_key=api_key)
        prompt = build_prompt(code_input, language, mode)
        with st.spinner("Analyzing your code..."):
            try:
                result = call_llm(client, prompt)
            except APIError as e:
                st.error(f"API error: {e}")
                st.stop()
            except json.JSONDecodeError:
                st.error(
                    "The model returned a response that wasn't valid JSON. "
                    "Please try again."
                )
                st.stop()

        st.success(f"Detected language: {result.get('language', 'Unknown')}")

        if mode == "explain":
            st.subheader("📌 Summary")
            st.write(result.get("summary", ""))

            st.subheader("⚙️ How it works")
            for i, step in enumerate(result.get("how_it_works", []), start=1):
                st.markdown(f"**{i}.** {step}")

            col1, col2 = st.columns(2)
            with col1:
                st.subheader("⏱ Time Complexity")
                st.info(result.get("time_complexity", "N/A"))
            with col2:
                st.subheader("💾 Space Complexity")
                st.info(result.get("space_complexity", "N/A"))

            st.subheader("🔑 Important functions/variables")
            for item in result.get("important_elements", []):
                st.markdown(f"- **`{item.get('name', '')}`** — {item.get('purpose', '')}")

        elif mode == "improve":
            st.subheader("🔍 Issues & suggestions")
            for issue in result.get("issues", []):
                st.markdown(f"- {issue}")

            st.subheader("✅ Improved code")
            st.code(result.get("improved_code", ""), language=language.lower() if language != "Auto-detect" else None)

            st.subheader("📝 Explanation")
            st.write(result.get("explanation", ""))

        else:  # optimize
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Original complexity")
                st.info(result.get("original_complexity", "N/A"))
            with col2:
                st.subheader("Optimized complexity")
                st.success(result.get("optimized_complexity", "N/A"))

            st.subheader("🚀 Optimized code")
            st.code(result.get("optimized_code", ""), language=language.lower() if language != "Auto-detect" else None)

            st.subheader("📝 Explanation")
            st.write(result.get("explanation", ""))
else:
    st.info("Paste code, choose a mode, and click **Run** to get started.")
