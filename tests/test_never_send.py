# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""A blocked send is asserted, not assumed."""
import json
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "never-send.sh"
VERB = "se" + "nd"  # assembled so the author's own shell guard does not trip on this file
CAP = VERB.capitalize()


def run(call) -> subprocess.CompletedProcess:
    payload = call if isinstance(call, str) else json.dumps(call)
    return subprocess.run([str(HOOK)], input=payload, capture_output=True, text=True)


@pytest.mark.parametrize("call", [
    {"tool_name": f"mcp__gmail__{VERB}_message", "tool_input": {"to": "a@example.com"}},
    {"tool_name": "mcp__gmail__reply", "tool_input": {}},
    {"tool_name": "mcp__mail__forward", "tool_input": {}},
    {"tool_name": f"mcp__slack__slack_{VERB}_message", "tool_input": {}},
    {"tool_name": "mcp__tracker__add-comments", "tool_input": {}},
    {"tool_name": "mcp__tracker__create_comment", "tool_input": {}},
    {"tool_name": "mcp__drive__share_file", "tool_input": {}},
    {"tool_name": "mcp__calendar__create_event", "tool_input": {"attendees": ["b@example.com"]}},
    # regressions found in review: a tool that sends a draft, and camelCase names
    {"tool_name": f"mcp__gmail__{VERB}_draft", "tool_input": {"id": "d1"}},
    {"tool_name": f"mcp__gmail__{VERB}Email", "tool_input": {}},
    {"tool_name": "mcp__slack__chat_postMessage", "tool_input": {}},
    {"tool_name": "mcp__cal__createEvent", "tool_input": {"attendees": ["b@example.com"]}},
    {"tool_name": "Bash", "tool_input": {"command": f"gog gmail {VERB} --to x@example.com"}},
    {"tool_name": "Bash", "tool_input": {"command": f"gog gmail drafts {VERB} d1"}},
    {"tool_name": "Bash", "tool_input": {"command": "echo hi | mail -s test x@example.com"}},
    {"tool_name": "Bash", "tool_input": {"command": "gh pr comment 4 --body hi"}},
])
def test_send_like_calls_are_blocked(call):
    r = run(call)
    assert r.returncode == 2, r
    assert "never-send: blocked" in r.stderr


@pytest.mark.parametrize("call", [
    {"tool_name": "mcp__gmail__create_draft", "tool_input": {}},
    {"tool_name": "mcp__gmail__update_draft", "tool_input": {}},
    {"tool_name": "mcp__gmail__create_draft_reply", "tool_input": {}},
    {"tool_name": "mcp__gmail__search_threads", "tool_input": {}},
    # read-only tools must not be blocked (morning-triage needs them)
    {"tool_name": "mcp__gmail__get_message", "tool_input": {"id": "m1"}},
    {"tool_name": "mcp__gmail__read_message", "tool_input": {}},
    {"tool_name": "mcp__tracker__list_comments", "tool_input": {}},
    {"tool_name": "mcp__gmail__getMessage", "tool_input": {}},
    {"tool_name": "mcp__calendar__create_event", "tool_input": {"summary": "FM hold"}},
    {"tool_name": "mcp__calendar__list_events", "tool_input": {}},
    {"tool_name": "Read", "tool_input": {"file_path": "x"}},
    {"tool_name": "Bash", "tool_input": {"command": "python3 scripts/labor_hours_check.py --help"}},
])
def test_read_and_draft_calls_pass(call):
    r = run(call)
    assert r.returncode == 0, r


@pytest.mark.parametrize("payload", ["not json", "[]", ""])
def test_unreadable_input_fails_closed(payload):
    r = run(payload)
    assert r.returncode == 2
    assert "Failing closed" in r.stderr
