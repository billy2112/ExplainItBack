import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from llm import filter_leak
from prompts import SOCRATIC_SYSTEM, GAP_REPORT_SYSTEM


def test_filter_leak_clean():
    assert filter_leak("What do you think?") == "What do you think?"


def test_filter_leak_blocks_answer():
    out = filter_leak("The answer is 42.")
    assert "almost gave it away" in out


def test_prompts_nonempty():
    assert "never" in SOCRATIC_SYSTEM.lower()
    assert "JSON" in GAP_REPORT_SYSTEM
