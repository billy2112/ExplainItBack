# Explain-It-Back

A Socratic AI study tutor: you explain a concept in your own words, and the AI probes your gaps -- it never hands you the answer. Produces a gap report with practice questions.

## Problem
Students passively re-read notes and get false confidence; they cannot tell what they actually misunderstand until exam day. Most AI helpers deepen this by handing out answers.

## Solution
Explain-It-Back flips the flow: the student teaches the AI. The AI classifies understanding (solid / partial / misconception), asks one probing question at a time, and refuses to reveal the answer. At the end it emits a gap report (nailed, shaky, misconceptions, 3 practice questions, study-next).

## Who benefits
High-school / early-university students studying solo, especially STEM/conceptual subjects.

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# fill GROQ_API_KEY (free tier) or GEMINI_API_KEY
streamlit run app.py
```

## Features
- Multi-turn Socratic dialogue (AI asks, never answers)
- Gap report: nailed / shaky / misconceptions / practice questions / study next
- Local session history (JSON)
- Optional notes/PDF grounding

## AI implementation
- Model: Groq free tier `llama-3.3-70b-versatile` (default) or Google Gemini free tier `gemini-1.5-flash`, selectable via `LLM_PROVIDER`.
- `llm.py` wraps both behind one `chat(messages, system)` function; `prompts.py` enforces Socratic rules and structured JSON gap reports.
- A `filter_leak` guard softens any accidental direct-answer phrasing.
- Temperature 0.3 for consistent evaluation; 0.2 for the final JSON report.

## Tech
Python 3.11+, Streamlit, Groq/Gemini SDK, pypdf (optional), python-dotenv.

## Tests
```bash
pytest -q
```

## Demo (https://explainitback-hhjeao9lowhsze495exdqq.streamlit.app/)
1. Enter topic "photosynthesis"; paste a flawed explanation ("plants eat sunlight").
2. Watch the AI ask a probing question; revise.
3. Finish -> gap report + 3 practice questions.
4. Reload a saved session from the sidebar.

## My contribution
Built the full app end-to-end: Socratic prompt design, multi-turn state management in Streamlit, provider-agnostic LLM wrapper, JSON session storage, PDF grounding, leak guard, and unit tests. Used an AI coding assistant for scaffolding; prompts and logic were reviewed and adjusted by me.

## Credits
- Groq / Google Gemini free-tier APIs
- Streamlit, pypdf (open source)
No API keys or secrets are committed (`.env` is gitignored).

## License
MIT
