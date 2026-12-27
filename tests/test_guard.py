"""Tests for the guard, which sits in front of every tool call an agent makes.

It earns that place only if it blocks what the rules forbid and nothing an agent does all day: one
that cries wolf gets switched off, and one that misses is worse than none. So the tests hold both
sides, and run the script as a tool's hook does, with the message that tool sends.
"""

import importlib.util
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

GUARD = Path(__file__).resolve().parents[1] / ".agents" / "hooks" / "intelligence-guard.py"
FORBIDDEN = "git commit --no-verify -m x"


def load_guard():
    """The guard as a module. Its file name holds a hyphen, so a plain import can't name it."""
    spec = importlib.util.spec_from_file_location("guard", GUARD)
    module = importlib.util.module_from_spec(spec)
    sys.modules["guard"] = module  # a dataclass looks its own module up while it is built
    spec.loader.exec_module(module)
    return module


guard = load_guard()


def run_guard(*options, text=""):
    return subprocess.run(
        [sys.executable, "-I", str(GUARD), *options], input=text, capture_output=True, text=True
    )


def send(payload):
    return run_guard(text=json.dumps(payload))


def claude_code(command):
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "Try it"},
        "cwd": "/work",
    }


def denial_of(line):
    return guard.judge(guard.Call("Bash", {"command": line}))


class EachToolsMessage(unittest.TestCase):
    """A call is read, and refused in the way its tool listens for."""

    def assert_blocked_by_exit_code(self, payload):
        result = send(payload)
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertIn("(OPS-004)", result.stderr)
        self.assertEqual("", result.stdout)

    def test_claude_code_is_blocked(self):
        self.assert_blocked_by_exit_code(claude_code(FORBIDDEN))

    def test_codex_is_blocked(self):
        self.assert_blocked_by_exit_code(
            {"turn_id": "1", "tool_name": "Bash", "tool_input": {"command": FORBIDDEN}}
        )

    def test_a_command_sent_as_a_list_of_words_is_blocked(self):
        self.assert_blocked_by_exit_code(claude_code(["bash", "-lc", FORBIDDEN]))

    def test_copilot_is_blocked(self):
        self.assert_blocked_by_exit_code({"toolName": "bash", "toolArgs": {"command": FORBIDDEN}})

    def test_copilot_is_blocked_when_it_sends_the_arguments_as_text(self):
        arguments = json.dumps({"command": FORBIDDEN})
        self.assert_blocked_by_exit_code({"toolName": "bash", "toolArgs": arguments})

    def test_grok_build_is_blocked(self):
        self.assert_blocked_by_exit_code(
            {
                "hookEventName": "PreToolUse",
                "toolName": "Bash",
                "toolInput": {"command": FORBIDDEN},
                "workspaceRoot": "/work",
            }
        )

    def test_antigravity_is_blocked_by_a_decision_on_standard_output(self):
        result = send(
            {
                "toolCall": {"name": "run_command", "args": {"CommandLine": FORBIDDEN}},
                "hookEventName": "PreToolUse",
            }
        )
        self.assertEqual(0, result.returncode, "Antigravity ignores a hook that fails")
        decision = json.loads(result.stdout)
        self.assertEqual("deny", decision["decision"])
        self.assertIn("(OPS-004)", decision["reason"])


class WhatPasses(unittest.TestCase):
    """What is not forbidden goes through in silence, so the tool's own permissions decide."""

    def assert_silent(self, result):
        self.assertEqual((0, "", ""), (result.returncode, result.stdout, result.stderr))

    def test_an_ordinary_command_passes(self):
        self.assert_silent(send(claude_code("git commit -m 'fix the parser'")))

    def test_an_ordinary_antigravity_call_passes(self):
        call = {"name": "run_command", "args": {"CommandLine": "npm test"}}
        self.assert_silent(send({"toolCall": call}))

    def test_a_call_without_a_command_passes(self):
        self.assert_silent(send({"tool_name": "Read", "tool_input": {"file_path": "/etc/hosts"}}))

    def test_a_message_that_is_not_json_passes(self):
        self.assert_silent(run_guard(text="not json"))

    def test_a_message_that_is_a_list_passes(self):
        self.assert_silent(send([{"tool_input": None}]))

    def test_a_call_without_arguments_passes(self):
        self.assert_silent(send({"tool_name": "Bash", "tool_input": None}))

    def test_a_bug_in_the_guard_lets_the_call_through_and_says_so(self):
        errors = io.StringIO()
        with (
            mock.patch.object(guard, "judge", side_effect=RuntimeError("boom")),
            redirect_stderr(errors),
        ):
            self.assertEqual(0, guard.run_hook(json.dumps(claude_code("ls"))))
        self.assertIn("let this call through: RuntimeError('boom')", errors.getvalue())


class ByHand(unittest.TestCase):
    """The --command option judges a line without running it."""

    def test_a_forbidden_line_is_refused(self):
        result = run_guard("--command", FORBIDDEN)
        self.assertEqual(2, result.returncode)
        self.assertIn("(OPS-004)", result.stderr)

    def test_any_other_line_is_let_through(self):
        result = run_guard("--command", "echo ran it")
        self.assertEqual((0, "The guard lets this through.\n"), (result.returncode, result.stdout))


class SkippedHooks(unittest.TestCase):
    """OPS-004: a check that blocks an agent is fixed or reported, and never skipped."""

    def test_every_way_to_skip_them_is_blocked(self):
        for line in (
            "git commit --no-verify -m x",
            "git commit -n -m x",
            "git commit -anm x",
            "git commit -m x -n",
            "git push --no-verify origin feat/work",
            "git merge --no-verify other",
            "git -C app commit --no-verify",
            "git -c core.hooksPath=/dev/null commit -m x",
            "git -c user.name=x -c core.hookspath= commit",
            "HUSKY=0 git commit -m x",
            "SKIP=gitleaks git commit -m x",
            "env LEFTHOOK=false git push",
            "/usr/bin/git commit --no-verify",
        ):
            with self.subTest(line=line):
                denial = denial_of(line)
                self.assertIsNotNone(denial)
                self.assertEqual("OPS-004", denial.rule)

    def test_a_command_that_only_looks_like_it_passes(self):
        for line in (
            "git commit -m 'explain --no-verify'",
            "git commit -m --no-verify",
            "git commit --message --no-verify",
            "git commit -mn",
            "git commit -uno -m x",
            "git commit -Snicola@example.com -m x",
            "git commit -S -m x",
            "git commit -C HEAD",
            "git merge -m --no-verify other",
            "git log -n 5",
            "git push -n origin feat/work",
            "git commit -m x -- --no-verify",
            "git -c user.name=core.hooksPath= commit",
            "HUSKY=1 git commit -m x",
            "grep -- --no-verify README.md",
            "echo git commit --no-verify",
        ):
            with self.subTest(line=line):
                self.assertIsNone(denial_of(line))


class ReadingAShellLine(unittest.TestCase):
    """A forbidden command is found wherever a line hides it, and text is never taken for one."""

    def test_a_command_anywhere_in_a_line_is_found(self):
        for line in (
            f"cd app && {FORBIDDEN}",
            f"make lint; {FORBIDDEN}",
            f"make lint || {FORBIDDEN}",
            f"make lint\n{FORBIDDEN}",
            f"({FORBIDDEN})",
            f"echo $({FORBIDDEN})",
            f'echo "$(echo $({FORBIDDEN}))"',
            f"echo `{FORBIDDEN}`",
            f"a=`{FORBIDDEN}` make",
            f'echo "`{FORBIDDEN}`"',
            f"cat <({FORBIDDEN})",
            f"bash -c '{FORBIDDEN}'",
            f"bash -lc '{FORBIDDEN}'",
            "HUSKY=0 sh -c 'git commit -m x'",
            f"eval '{FORBIDDEN}'",
            f"sudo -u me nice -n 5 {FORBIDDEN}",
            f"timeout 30s {FORBIDDEN}",
            f"xargs -I @ {FORBIDDEN}",
            f"{FORBIDDEN} > log 2>&1",
            f"2> log {FORBIDDEN}",
            f"cat <<'END' > notes\nhello\nEND\n{FORBIDDEN}",
            f"make  # don't wait\n{FORBIDDEN}",
            f"if make; then {FORBIDDEN}; fi",
            f"if ! {FORBIDDEN}; then make; fi",
            f"for each in a b; do {FORBIDDEN}; done",
            f"while ! {FORBIDDEN}; do sleep 1; done",
            f"if make; then sudo {FORBIDDEN}; else make lint; fi",
        ):
            with self.subTest(line=line):
                self.assertIsNotNone(denial_of(line))

    def test_text_is_never_taken_for_a_command(self):
        for line in (
            f"cat <<'END' > notes\n{FORBIDDEN}\nEND",
            f"cat <<-END > notes\n\t{FORBIDDEN}\n\tEND\necho done",
            f"echo '; {FORBIDDEN}'",
            f'echo "a && {FORBIDDEN}"',
            f"echo 'a ` in text' '; {FORBIDDEN}'",
            f"cat <<< '{FORBIDDEN}'",
            f"echo then {FORBIDDEN}",
            "",
            "$(",
            "'",
        ):
            with self.subTest(line=line):
                self.assertIsNone(denial_of(line))


if __name__ == "__main__":
    unittest.main()
