# 🧠 AI Code Explainer

A Generative AI web app (Streamlit + Anthropic Claude API) that explains any
pasted code snippet in beginner-friendly language — covering what it does,
how it works, time/space complexity, and the important functions/variables.

## Features

- Paste code in any language and get a structured, beginner-friendly explanation:
  - What the code does (summary)
  - How it works (step-by-step)
  - Time complexity
  - Space complexity
  - Important functions / variables
- **Multi-language support**: Python, C++, Java, JavaScript, TypeScript, C, Go, Rust (or auto-detect)
- **Bonus — "Improve this code"**: get a list of issues + an improved version with explanation
- **Bonus — "Generate optimized version"**: get a more time/space-efficient rewrite with a before/after complexity comparison

## Tech Stack

- Python
- [Streamlit](https://streamlit.io/) — UI
- [Anthropic API](https://docs.anthropic.com/) (Claude) — the LLM backend

## Project Structure

```
ai-code-explainer/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .env.example        # Example environment file for the API key
└── README.md
```

## Setup & Run Locally

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd ai-code-explainer
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Get an Anthropic API key**
   - Sign up / log in at [console.anthropic.com](https://console.anthropic.com/)
   - Create an API key

5. **Set your API key** — either:
   - Paste it directly into the sidebar text field when the app is running, **or**
   - Set it as an environment variable so it's picked up automatically:
     ```bash
     export ANTHROPIC_API_KEY=your_api_key_here   # On Windows: set ANTHROPIC_API_KEY=your_api_key_here
     ```
   - (Optional) Copy `.env.example` to `.env` and fill in your key if you use a tool like `python-dotenv` — the app itself reads directly from the `ANTHROPIC_API_KEY` environment variable.

6. **Run the app**
   ```bash
   streamlit run app.py
   ```

7. Open the URL shown in your terminal (usually `http://localhost:8501`).

## How to Use

1. Enter your Anthropic API key in the sidebar (if not set as an environment variable).
2. Select the programming language, or leave it on "Auto-detect".
3. Choose a mode: **Explain**, **Improve this code**, or **Generate optimized version**.
4. Paste your code into the text box.
5. Click **Run** and view the structured results.

### Example snippet to try

```python
def fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)
```

## Notes

- This is a Gen AI / Python task (not a web-hosting requirement task), so no
  live deployment link is required. It can optionally be deployed for free on
  [Streamlit Community Cloud](https://streamlit.io/cloud) by connecting this
  GitHub repo and setting `ANTHROPIC_API_KEY` as a secret.
- The app validates that the model's response is well-formed JSON and shows
  a clear error if the API call fails or the key is missing.
