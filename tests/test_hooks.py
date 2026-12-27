"""Tests for the hooks that give Claude Code the rules and put the guard in front of its tools.

A hook that names a missing file, or a tool nobody has, fails without a word: the session just runs
with no rules and no guard. So these tests run each command in hooks.json the way Claude Code does.
"""

import json
import re
import subprocess
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / ".agents"
HOOKS = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
RULES = (PLUGIN / "AGENTS.md").read_text(encoding="utf-8")
# Claude Code keeps this much of what a hook adds. Longer text goes to a file, with a preview.
MOST_CHARACTERS = 10_000


def run_hooks(event, payload):
    """What each hook of an event answers, run with the plugin's folder filled in."""
    answers = []
    for group in HOOKS[event]:
        for hook in group["hooks"]:
            words = [
                word.replace("${CLAUDE_PLUGIN_ROOT}", str(PLUGIN))
                for word in (hook["command"], *hook["args"])
            ]
            answers.append(
                subprocess.run(
                    words,
                    input=json.dumps({"hook_event_name": event, **payload}),
                    capture_output=True,
                    text=True,
                )
            )
    return answers


class LoadingTheRules(unittest.TestCase):
    def test_a_session_and_a_helper_agent_each_get_all_the_rules(self):
        for event in ("SessionStart", "SubagentStart"):
            with self.subTest(event=event):
                (answer,) = run_hooks(event, {"cwd": "/"})
                self.assertEqual("", answer.stderr)
                given = json.loads(answer.stdout)["hookSpecificOutput"]
                self.assertEqual({"hookEventName": event, "additionalContext": RULES}, given)

    def test_the_rules_come_back_after_a_clear_and_a_summary(self):
        (group,) = HOOKS["SessionStart"]
        self.assertEqual({"startup", "clear", "compact"}, set(group["matcher"].split("|")))

    def test_the_rules_fit_what_a_hook_may_add(self):
        self.assertLess(len(RULES), MOST_CHARACTERS)


class RunningTheGuard(unittest.TestCase):
    def test_a_forbidden_command_is_blocked_and_another_passes(self):
        for command, code in (("git commit --no-verify -m x", 2), ("ls", 0)):
            with self.subTest(command=command):
                call = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": "/"}
                (answer,) = run_hooks("PreToolUse", call)
                self.assertEqual(code, answer.returncode)

    def test_it_sees_the_tools_it_judges_and_no_others(self):
        (group,) = HOOKS["PreToolUse"]
        matcher = re.compile(group["matcher"])
        judged = "Bash PowerShell Read Grep Edit MultiEdit Write NotebookEdit mcp__github__x"
        for tool in judged.split():
            with self.subTest(tool=tool):
                self.assertTrue(matcher.search(tool))
        for tool in ("Agent", "Glob", "TodoWrite", "WebSearch"):
            with self.subTest(tool=tool):
                self.assertFalse(matcher.search(tool))


if __name__ == "__main__":
    unittest.main()
