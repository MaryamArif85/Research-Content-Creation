# CrewAI Content Research & Generation Platform

An AI-powered multi-agent content research, strategy, writing, fact-checking, and SEO generation platform built with **CrewAI**, **Streamlit**, and **`pytest`**, featuring round-robin rotation and rate-limit fallback across Groq (`openai/gpt-oss-120b`) and Google Gemini API keys.

---

![CI/CD Pipeline](https://github.com/MaryamArif85/Research-Content-Creation/actions/workflows/ci-cd.yml/badge.svg)
🚀 **Live App:** [Open Live App](https://research-content-creation-cyvnzlyxonyygu3pehscua.streamlit.app/)
💻 **Repo:** [View on GitHub](https://github.com/MaryamArif85/Research-Content-Creation)

## Architecture & Agent Workflow

The platform runs a sequential 5-agent pipeline on a user-supplied topic (for example, `"Impact of Artificial Intelligence in Healthcare"`):

1. **Research Agent (`Senior Topic Researcher`)** — Collects structured overview notes, trends, real-world use cases, challenges/limitations, and key takeaways.
2. **Content Strategist Agent (`Content Strategist`)** — Identifies the target audience, core angle/thesis, and a section-by-section article outline grounded in the research brief.
3. **Content Writer Agent (`Technical & Editorial Content Writer`)** — Drafts a structured, readable Markdown article following the outline and research findings.
4. **Editor & Fact-Checker Agent (`Senior Editor and Fact-Checker`)** — Reviews clarity, grammar, consistency, and flow, and audits claims against the research notes.
5. **SEO Agent (`SEO Specialist`)** — Produces an SEO title, meta description, target keywords, suggested `H1`/`H2`/`H3` headings, and the consolidated final report.

---

## Project Structure

```text
Research&ContentCreation/
├── .env.example
├── .gitignore
├── app.py
├── pytest.ini
├── README.md
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── agents.py
│   ├── config.py
│   ├── crew.py
│   ├── main.py
│   └── tasks.py
└── tests/
    ├── __init__.py
    └── test_pipeline.py
```

---

## Prerequisites & Installation

1. **Create and activate a virtual environment** (Python 3.10–3.13 recommended):

   ```bash
   python -m venv venv
   source venv/Scripts/activate   # Windows Git Bash
   # or: venv\Scripts\activate     # Windows CMD / PowerShell
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:

   Copy `.env.example` to `.env` and add your API keys:

   ```bash
   cp .env.example .env
   ```

   ```env
   # Groq API Keys (2 keys)
   GROQ_API_KEY_1=your_groq_key_1
   GROQ_API_KEY_2=your_groq_key_2

   # Gemini API Keys (2 keys)
   GEMINI_API_KEY_1=your_gemini_key_1
   GEMINI_API_KEY_2=your_gemini_key_2

   # Optional model overrides
   # GROQ_MODELS=groq/openai/gpt-oss-120b
   # GEMINI_MODELS=gemini/gemini-2.5-flash
   ```

---

## Running Tests (`pytest`)

* **Fast unit & mocked tests (default for development and CI):**

  ```bash
  pytest -v -m "not live"
  ```

* **Live LLM evaluation test (uses configured Groq/Gemini API keys):**

  ```bash
  pytest -v -m live
  ```

---

## Running the App & CLI

* **Streamlit Web UI:**

  ```bash
  streamlit run app.py
  ```

* **Command-Line Interface (saves `output/final_report.md`):**

  ```bash
  python -m src.main --topic "Impact of Artificial Intelligence in Healthcare"
  ```

---

## Deployment & CI/CD

1. **GitHub:** Ensure `.env` and `venv/` are ignored via `.gitignore`, then push your repository to `main`.
2. **Streamlit Community Cloud:** Create a new app pointing to `app.py` on `main`, and add `GROQ_API_KEY_1`, `GROQ_API_KEY_2`, `GEMINI_API_KEY_1`, and `GEMINI_API_KEY_2` under **Advanced settings → Secrets**.
3. **CI/CD:** GitHub Actions (`.github/workflows/ci-cd.yml`) automatically runs `pytest -v` on pushes and pull requests to `main`. Streamlit Community Cloud automatically redeploys the live app after every push to `main`.
