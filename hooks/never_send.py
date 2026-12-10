#!/usr/bin/env python3
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
"""Never-send guard for condo-fm-toolkit (PreToolUse hook).

Facilities work touches residents, owners, vendors and the board. A wrong
message sent on someone's behalf cannot be unsent, so this plugin drafts and
never sends. The hook blocks (exit 2):

- any connector tool whose name contains a send verb (send, reply, forward,
  post, publish, share, invite, notify, comment, ...), even if the name also
  says "draft" (a tool that sends a draft still sends);
- a connector tool that creates or adds a message or comment;
- a calendar event created or changed with attendees (invitations go out);
- shell commands that send mail or post messages;
- input it cannot read (fail closed).

Draft tools whose name starts with create/update/save/get/list/read/delete/
search pass (create_draft, create_draft_reply), unless the name also says
send, publish, post or submit. Read-only tools such as get_message or
list_comments pass. Any other name with a send verb is blocked, so a few
draft tools named like "send_message_draft" are blocked too; that false
positive is deliberate.
"""
from __future__ import annotations

import json
import re
import sys

SEND_VERBS = {"send", "reply", "forward", "publish", "post", "invite", "share", "broadcast",
              "notify", "comment", "respond", "submit", "dm"}
MESSAGE_NOUNS = {"message", "messages", "comment", "comments", "mail", "email", "emails"}
CREATE_VERBS = {"create", "add", "new", "write", "insert", "schedule", "append"}
DRAFT_SAFE_FIRST = {"create", "update", "save", "get", "list", "read", "delete", "search"}
EVENT_WORDS = {"event", "events", "meeting", "invite"}
EVENT_CHANGES = {"create", "update", "move", "reschedule", "add", "insert", "patch"}
GUEST_KEYS = ("attendees", "invitees", "guests", "participants")
SHELL_PATTERNS = [
    r"\bgmail\s+(drafts?\s+)?send\b", r"\bsendmail\b", r"(^|[;&|(]\s*)mail\s+-s\b",
    r"\bmutt\b", r"\bmsmtp\b", r"\bswaks\b",
    r"\bgh\s+(pr|issue)\s+comment\b", r"\bgh\s+pr\s+review\b", r"\bgh\s+api\b.*\bcomments\b",
    r"\bcurl\b.*(sendMessage|/messages\b|/send\b|chat\.postMessage|/comments\b)",
]


def tokens(name: str) -> list[str]:
    last = name.split("__")[-1]
    last = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", last)  # sendEmail -> send_Email
    return [t for t in re.split(r"[_\-\s.]+", last.lower()) if t]


def decide(call: dict) -> str | None:
    """Return a reason to block, or None to allow."""
    name = call.get("tool_name", "")
    args = call.get("tool_input", {}) or {}
    if name == "Bash":
        cmd = args.get("command", "")
        for pat in SHELL_PATTERNS:
            if re.search(pat, cmd):
                return f"shell command matches send pattern /{pat}/"
        return None
    if not name.startswith("mcp__"):
        return None
    toks = tokens(name)
    tset = set(toks)
    if tset & EVENT_WORDS and tset & EVENT_CHANGES:
        if any(args.get(k) for k in GUEST_KEYS):
            return "calendar event with attendees sends invitations"
        if not (tset & SEND_VERBS - {"invite"}):
            return None
    if (tset & {"draft", "drafts"} and toks[0] in DRAFT_SAFE_FIRST
            and not tset & {"send", "publish", "post", "submit"}):
        return None  # create_draft, update_draft, create_draft_reply ...
    hit = tset & SEND_VERBS
    if hit:
        return f"tool name contains '{sorted(hit)[0]}'"
    if tset & CREATE_VERBS and tset & MESSAGE_NOUNS:
        return "tool creates a message or comment"
    return None


def main() -> int:
    try:
        call = json.load(sys.stdin)
        if not isinstance(call, dict):
            raise ValueError("hook input is not an object")
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"never-send: blocked (could not read hook input: {exc}). Failing closed.",
              file=sys.stderr)
        return 2
    reason = decide(call)
    if reason:
        print(f"never-send: blocked {call.get('tool_name')} ({reason}). This plugin drafts only. "
              "Create a draft and tell the user to review and send it manually.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
