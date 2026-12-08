import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from storage import new_session, save, load, list_sessions


def test_session_roundtrip():
    s = new_session("test topic")
    sid = s["id"]
    s["turns"] = [{"role": "user", "content": "hi"}]
    save(s)
    loaded = load(sid)
    assert loaded["topic"] == "test topic"
    assert loaded["turns"][0]["content"] == "hi"


def test_list_sessions():
    lst = list_sessions()
    assert isinstance(lst, list)
