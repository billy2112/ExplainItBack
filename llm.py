import os
import requests
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
MODEL = os.getenv("LLM_MODEL")


def _groq(messages, system, temperature=0.3):
    from groq import Groq

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    model = MODEL or "llama-3.3-70b-versatile"
    msgs = [{"role": "system", "content": system}] + messages
    r = client.chat.completions.create(model=model, messages=msgs, temperature=temperature)
    return r.choices[0].message.content.strip()


def _gemini(messages, system, temperature=0.3):
    import google.generativeai as genai

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = MODEL or "gemini-1.5-flash"
    m = genai.GenerativeModel(model, system_instruction=system)
    history = []
    for msg in messages[:-1]:
        role = "user" if msg["role"] == "user" else "model"
        history.append({"role": role, "parts": [msg["content"]]})
    chat = m.start_chat(history=history)
    r = chat.send_message(messages[-1]["content"], generation_config={"temperature": temperature})
    return r.text.strip()


def _openai_compat(messages, system, temperature, api_key, base_url, model):
    url = base_url.rstrip("/") + "/chat/completions"
    msgs = [{"role": "system", "content": system}] + messages
    payload = {"model": model, "messages": msgs, "temperature": temperature}
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    r = requests.post(url, json=payload, headers=headers, timeout=90)
    r.raise_for_status()
    data = r.json()
    return data["choices"][0]["message"]["content"].strip()


def chat(messages, system, temperature=0.3):
    if PROVIDER == "gemini":
        return _gemini(messages, system, temperature)
    if PROVIDER in ("bazaarlink", "openai", "openai_compat"):
        if PROVIDER == "bazaarlink":
            api_key = os.getenv("BAZAARLINK_API_KEY") or os.getenv("OPENAI_API_KEY")
            base_url = os.getenv("BAZAARLINK_BASE_URL") or "https://api.bazaarlink.ai/v1"
            model = MODEL or os.getenv("BAZAARLINK_MODEL") or "qwen/qwen3.7-flash:free"
        else:
            api_key = os.getenv("OPENAI_API_KEY")
            base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
            model = MODEL or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        return _openai_compat(messages, system, temperature, api_key, base_url, model)
    return _groq(messages, system, temperature)


def filter_leak(text):
    """Best-effort guard: if the model accidentally states a direct answer, soften."""
    banned = ["the answer is", "correct answer:", "solution:"]
    low = text.lower()
    for b in banned:
        if b in low:
            return "I almost gave it away. Let me rephrase as a question instead.\n" + text.split(b, 1)[-1][:80]
    return text
