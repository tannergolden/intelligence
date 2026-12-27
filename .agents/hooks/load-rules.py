#!/usr/bin/env python3
"""Give Claude Code the universal rules when a session or a helper agent starts.

A plugin has no way to add a file of rules, but the text a hook answers with goes into the agent's
context. `hooks.json` runs this as a session starts, is cleared or has been summarized, and as each
helper agent starts, since a helper doesn't see what its session was given.

It needs only the standard library of the Python 3.9 that macOS carries, and it makes no network
call.
"""

import json
import sys
from pathlib import Path

RULES = Path(__file__).resolve().parent.parent / "AGENTS.md"


def main() -> int:
    event = json.load(sys.stdin)["hook_event_name"]
    rules = RULES.read_text(encoding="utf-8")
    answer = {"hookEventName": event, "additionalContext": rules}
    print(json.dumps({"hookSpecificOutput": answer}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
