import json

import streamlit as st

from llm import chat, filter_leak
from prompts import SOCRATIC_SYSTEM, GAP_REPORT_SYSTEM
from storage import new_session, save, list_sessions, load

st.set_page_config(page_title="Explain-It-Back", page_icon="🧠", layout="centered")

st.title("🧠 Explain-It-Back")
st.caption("Teach the AI a concept. It will probe your gaps — and never hand you the answer.")

# Sidebar: past sessions
with st.sidebar:
    st.header("Sessions")
    sessions = list_sessions()
    for s in sessions[:10]:
        if st.button(f"{s['topic']} ({s['id']})", key=f"load_{s['id']}"):
            st.session_state.session = s
            st.session_state.turns = s.get("turns", [])
            st.session_state.report = s.get("report")
            st.rerun()
    if st.button("New session"):
        for k in ("session", "turns", "report", "topic"):
            st.session_state.pop(k, None)
        st.rerun()

# Init state
if "turns" not in st.session_state:
    st.session_state.turns = []
if "session" not in st.session_state:
    st.session_state.session = None
if "report" not in st.session_state:
    st.session_state.report = None

# Topic + grounding
if st.session_state.session is None:
    topic = st.text_input("Topic you're studying", placeholder="e.g. photosynthesis")
    context = st.text_area("Optional: paste notes/text to ground the AI (max ~6000 chars)", height=120)
    pdf = st.file_uploader("Or upload a PDF", type=["pdf"])
    if pdf is not None:
        try:
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(pdf.read()))
            extracted = "\n".join(p.extract_text() or "" for p in reader.pages)
            context = (context + "\n\n" + extracted).strip()
        except Exception as e:
            st.warning(f"Could not read PDF: {e}")
    if len(context) > 6000:
        context = context[:6000]
        st.warning("Notes truncated to 6000 chars.")
    if st.button("Start", disabled=not topic.strip()):
        sess = new_session(topic.strip())
        sess["context"] = context.strip()
        st.session_state.session = sess
        st.session_state.turns = []
        st.session_state.report = None
        # seed first AI turn
        seed = [{"role": "user", "content": f"I want to learn about: {topic.strip()}.\nMy explanation: (none yet)"}]
        if context.strip():
            seed[0]["content"] += f"\n\nGrounding notes:\n{context.strip()}"
        reply = chat(seed, SOCRATIC_SYSTEM)
        reply = filter_leak(reply)
        turn = {"role": "assistant", "content": reply}
        st.session_state.turns.append(turn)
        sess["turns"] = st.session_state.turns
        save(sess)
        st.rerun()
    st.stop()

session = st.session_state.session
st.subheader(f"Topic: {session['topic']}")

# Render turns
for t in st.session_state.turns:
    with st.chat_message(t["role"]):
        st.write(t["content"])

# Input
if st.session_state.report is None:
    user_input = st.chat_input("Explain it in your own words…")
    if user_input:
        st.session_state.turns.append({"role": "user", "content": user_input})
        msgs = [{"role": t["role"], "content": t["content"]} for t in st.session_state.turns]
        reply = chat(msgs, SOCRATIC_SYSTEM)
        reply = filter_leak(reply)
        st.session_state.turns.append({"role": "assistant", "content": reply})
        session["turns"] = st.session_state.turns
        save(session)
        st.rerun()

    col1, col2 = st.columns(2)
    if col1.button("Finish & get gap report"):
        with st.spinner("Building gap report…"):
            msgs = [{"role": t["role"], "content": t["content"]} for t in st.session_state.turns]
            raw = chat(msgs + [{"role": "user", "content": "Produce the gap report JSON now."}], GAP_REPORT_SYSTEM, temperature=0.2)
        try:
            report = json.loads(raw)
        except Exception:
            report = {"nailed": [], "shaky": [], "misconceptions": [], "practice_questions": [], "study_next": raw}
        st.session_state.report = report
        session["report"] = report
        save(session)
        st.rerun()
    if col2.button("Reset session"):
        for k in ("session", "turns", "report"):
            st.session_state.pop(k, None)
        st.rerun()
else:
    report = st.session_state.report
    st.success("Gap report")
    st.write("**You nailed:**")
    for x in report.get("nailed", []):
        st.write(f"- {x}")
    st.write("**Shaky / incomplete:**")
    for x in report.get("shaky", []):
        st.write(f"- {x}")
    st.write("**Misconceptions:**")
    for x in report.get("misconceptions", []):
        st.write(f"- {x}")
    st.write("**Practice questions:**")
    for i, q in enumerate(report.get("practice_questions", []), 1):
        st.write(f"{i}. {q}")
    st.info(report.get("study_next", ""))
    if st.button("New session"):
        for k in ("session", "turns", "report"):
            st.session_state.pop(k, None)
        st.rerun()
