import json
import os
import uuid
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "sessions")


def _ensure():
    os.makedirs(DATA_DIR, exist_ok=True)


def new_session(topic):
    _ensure()
    sid = str(uuid.uuid4())[:8]
    session = {
        "id": sid,
        "topic": topic,
        "created": datetime.now().isoformat(timespec="seconds"),
        "turns": [],
        "report": None,
    }
    save(session)
    return session


def save(session):
    _ensure()
    path = os.path.join(DATA_DIR, f"{session['id']}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(session, f, indent=2, ensure_ascii=False)


def load(sid):
    path = os.path.join(DATA_DIR, f"{sid}.json")
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def list_sessions():
    _ensure()
    out = []
    for fn in sorted(os.listdir(DATA_DIR), reverse=True):
        if fn.endswith(".json"):
            try:
                with open(os.path.join(DATA_DIR, fn), encoding="utf-8") as f:
                    s = json.load(f)
                out.append(s)
            except Exception:
                continue
    return out
