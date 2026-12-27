"""Tests for the setup script, each run in an empty home folder of its own.

It writes to files that people keep their own settings in, and it runs unattended. So these check
what it leaves alone and what it does when something is wrong, as well as what it installs.
"""

import ast
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SHARED = Path(__file__).resolve().parents[1] / ".agents"
SCRIPT = (SHARED / "setup" / "setup.sh").read_text(encoding="utf-8")
CODE = SCRIPT.split("<<'PY'", 1)[1].split("\n", 1)[1].split("\nPY\n", 1)[0]
SOURCE = "https://raw.githubusercontent.com/tannergolden/intelligence"
RULES = (SHARED / "AGENTS.md").read_text(encoding="utf-8")
RULE_FILES = (
    ".codex/AGENTS.md",
    ".copilot/copilot-instructions.md",
    ".gemini/AGENTS.md",
    ".grok/AGENTS.md",
)
# Claude Code gets these two from its plugin, and the setup script never installs itself.
NOT_INSTALLED = {"hooks/hooks.json", "hooks/load-rules.py", "setup/setup.sh"}


def value_of(name):
    """What the script sets a name to, read without running it."""
    for node in ast.parse(CODE, feature_version=(3, 9)).body:
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]).strip("()") == name:
            return ast.literal_eval(node.value)
    raise KeyError(name)


class Setup(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name) / "home"
        self.home.mkdir()
        self.release = Path(folder.name) / "release"
        shutil.copytree(SHARED, self.release / value_of("VERSION") / ".agents")

    def install(self, **environment):
        """Run the script against a copy of the release on this disk, and check that it exits 0."""
        script = SCRIPT.replace(SOURCE, self.release.as_uri())
        done = subprocess.run(
            ["/bin/sh"],
            input=script,
            env={"HOME": str(self.home), "PATH": "/usr/bin:/bin", **environment},
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, done.returncode, done.stderr)
        return done

    def read(self, name):
        return (self.home / name).read_text(encoding="utf-8")

    def put(self, name, text):
        path = self.home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def everything(self):
        files = (path for path in self.home.rglob("*") if path.is_file())
        return {str(path.relative_to(self.home)): path.read_bytes() for path in files}


class Installing(Setup):
    def test_each_agent_gets_the_rules_and_the_shared_files_are_in_place(self):
        done = self.install()
        self.assertEqual("", done.stderr)
        start, end = value_of("START, END")
        for name in RULE_FILES:
            with self.subTest(file=name):
                self.assertEqual(f"{start}\n\n{RULES.strip()}\n\n{end}\n", self.read(name))
        for name in (
            "PROMPTS.md",
            "hooks/intelligence-guard.py",
            "skills/follow-the-standards/SKILL.md",
        ):
            with self.subTest(file=name):
                self.assertEqual((SHARED / name).read_text("utf-8"), self.read(f".agents/{name}"))
        self.assertEqual(value_of("VERSION"), self.read(".agents/setup/version").strip())

    def test_nothing_of_claude_codes_is_touched(self):
        self.install()
        self.assertFalse((self.home / ".claude").exists())

    def test_a_second_run_changes_nothing(self):
        self.install()
        first = self.everything()
        self.install()
        self.assertEqual(first, self.everything())

    def test_a_later_release_replaces_the_rules_and_keeps_the_text_around_them(self):
        self.put(RULE_FILES[0], "My own line.\n")
        self.install()
        self.put(RULE_FILES[0], f"Above.\n{self.read(RULE_FILES[0])}".replace("SEC-001", "SEC-OLD"))
        self.install()
        text = self.read(RULE_FILES[0])
        self.assertTrue(text.startswith("Above.\n"))
        self.assertTrue(text.endswith("\nMy own line.\n"))
        self.assertEqual(1, text.count(RULES.strip()))
        self.assertNotIn("SEC-OLD", text)


class TurningOnTheGuard(Setup):
    def commands(self):
        """The guard's command in each agent's file, found where that agent looks for it."""
        codex = json.loads(self.read(".codex/hooks.json"))["hooks"]["PreToolUse"][-1]
        copilot = json.loads(self.read(".copilot/hooks/intelligence.json"))
        antigravity = json.loads(self.read(".gemini/config/hooks.json"))["intelligence"]
        grok = json.loads(self.read(".grok/hooks/intelligence.json"))["hooks"]["PreToolUse"][0]
        self.assertEqual(1, copilot["version"])
        return {
            "codex": codex["hooks"][0]["command"],
            "copilot": copilot["hooks"]["PreToolUse"][0]["bash"],
            "antigravity": antigravity["PreToolUse"][0]["hooks"][0]["command"],
            "grok": grok["hooks"][0]["command"],
        }

    def test_each_agents_command_runs_the_guard(self):
        self.install()
        bad = "git commit --no-verify -m x"
        calls = {
            "codex": {"tool_name": "Bash", "tool_input": {"command": bad}},
            "copilot": {"tool_name": "Bash", "tool_input": {"command": bad}},
            "antigravity": {"toolCall": {"name": "run_command", "args": {"CommandLine": bad}}},
            "grok": {"toolName": "Bash", "toolInput": {"command": bad}},
        }
        for agent, command in self.commands().items():
            with self.subTest(agent=agent):
                call = json.dumps({**calls[agent], "cwd": "/"})
                done = subprocess.run(
                    ["/bin/sh", "-c", command], input=call, capture_output=True, text=True
                )
                if agent == "antigravity":
                    self.assertEqual("deny", json.loads(done.stdout)["decision"])
                else:
                    self.assertEqual(2, done.returncode)

    def test_other_hooks_and_settings_stay(self):
        mine = {"matcher": "Bash", "hooks": [{"type": "command", "command": "mine"}]}
        after = {"matcher": "Edit", "hooks": [{"type": "command", "command": "after"}]}
        self.put(".codex/hooks.json", json.dumps({"hooks": {"PreToolUse": [mine], "Stop": [mine]}}))
        self.put(".gemini/config/hooks.json", json.dumps({"mine": {"Stop": []}}))
        self.install()
        # The guard keeps its place when another hook follows it, because Codex trusts it there.
        codex = json.loads(self.read(".codex/hooks.json"))
        codex["hooks"]["PreToolUse"].append(after)
        self.put(".codex/hooks.json", json.dumps(codex))
        self.install()
        self.assertEqual(codex, json.loads(self.read(".codex/hooks.json")))
        self.assertEqual(mine, codex["hooks"]["PreToolUse"][0])
        self.assertEqual([mine], codex["hooks"]["Stop"])
        self.assertEqual({"Stop": []}, json.loads(self.read(".gemini/config/hooks.json"))["mine"])

    def test_a_settings_file_it_cannot_read_is_left_alone_and_reported(self):
        self.put(".codex/hooks.json", "{ // a comment\n}")
        done = self.install()
        self.assertIn(".codex/hooks.json", done.stderr)
        self.assertEqual("{ // a comment\n}", self.read(".codex/hooks.json"))
        self.assertTrue((self.home / ".grok/hooks/intelligence.json").exists())
        self.assertFalse((self.home / ".agents/setup/version").exists())


class WhenItCannotInstall(Setup):
    def spoil(self):
        guard = self.release / value_of("VERSION") / ".agents/hooks/intelligence-guard.py"
        guard.write_text("print('something else')\n", encoding="utf-8")

    def test_a_file_that_is_not_the_released_one_installs_nothing_and_says_so(self):
        self.spoil()
        done = self.install()
        self.assertIn("intelligence-guard.py is not the file that was released", done.stderr)
        self.assertEqual(set(RULE_FILES), set(self.everything()))
        for name in RULE_FILES:
            with self.subTest(file=name):
                self.assertIn("The Universal Rules Are Missing", self.read(name))

    def test_a_download_that_fails_leaves_the_notice(self):
        shutil.rmtree(self.release)
        self.install()
        self.assertIn("The Universal Rules Are Missing", self.read(RULE_FILES[0]))

    def test_the_rules_it_had_stay_in_place(self):
        self.install()
        before = self.everything()
        self.spoil()
        self.install()
        self.assertEqual(before, self.everything())

    def test_the_next_run_that_works_replaces_the_notice(self):
        self.put(RULE_FILES[0], "My own line.\n")
        shutil.move(self.release, self.release.with_name("away"))
        self.install()
        shutil.move(self.release.with_name("away"), self.release)
        self.install()
        text = self.read(RULE_FILES[0])
        self.assertNotIn("Are Missing", text)
        self.assertIn(RULES.strip(), text)
        self.assertTrue(text.endswith("\nMy own line.\n"))

    def test_a_machine_without_python_still_starts(self):
        self.assertIn("python3 is missing", self.install(PATH="/nowhere").stderr)


class TheList(unittest.TestCase):
    def test_it_holds_the_checksum_of_every_file_an_agent_needs(self):
        paths = (path for path in SHARED.rglob("*") if path.is_file())
        names = {path.relative_to(SHARED).as_posix() for path in paths}
        names = {name for name in names if "__pycache__" not in name} - NOT_INSTALLED
        lines = (
            f"{hashlib.sha256((SHARED / name).read_bytes()).hexdigest()}  {name}\n"
            for name in sorted(names)
        )
        right = "".join(lines)
        message = f"\nIn .agents/setup/setup.sh, FILES has to hold:\n{right}"
        self.assertEqual(right, value_of("FILES"), message)

    def test_it_installs_a_release_and_never_a_branch(self):
        self.assertRegex(value_of("VERSION"), r"^v\d+\.\d+\.\d+(-rc\.\d+)?$")


if __name__ == "__main__":
    unittest.main()
