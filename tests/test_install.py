"""Tests for the installer, each run from a release on this disk into an empty home folder.

It writes to files that people keep their own text and settings in, and it runs unattended. So these
check what it leaves alone and what it takes out, as well as what it installs.
"""

import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SHARED = Path(__file__).resolve().parents[1] / ".agents"
CODE = (SHARED / "setup" / "install.py").read_text(encoding="utf-8")
RULES = (SHARED / "AGENTS.md").read_text(encoding="utf-8")
START, END = "<!-- UNIVERSAL RULES: START -->", "<!-- UNIVERSAL RULES: END -->"
BLOCK = f"{START}\n\n{RULES.strip()}\n\n{END}"
SKILL = "skills/follow-the-standards/SKILL.md"
GROK = ".grok/AGENTS.md"
RULE_FILES = (
    ".claude/CLAUDE.md",
    ".codex/AGENTS.md",
    ".copilot/copilot-instructions.md",
    ".gemini/AGENTS.md",
)
# Where the guard's command sits in each agent's own form of settings.
COMMANDS = {
    "claude": (".claude/settings.json", "hooks", "PreToolUse", -1, "hooks", 0, "command"),
    "codex": (".codex/hooks.json", "hooks", "PreToolUse", -1, "hooks", 0, "command"),
    "copilot": (".copilot/hooks/intelligence.json", "hooks", "PreToolUse", 0, "bash"),
    "antigravity": (
        *(".gemini/config/hooks.json", "intelligence", "PreToolUse"),
        *(0, "hooks", 0, "command"),
    ),
    "grok": (".grok/hooks/intelligence.json", "hooks", "PreToolUse", 0, "hooks", 0, "command"),
}


class Install(unittest.TestCase):
    platform = "linux"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name) / "home"
        self.home.mkdir()
        self.release = Path(folder.name) / "release"
        shutil.copytree(SHARED, self.release / ".agents")

    def install(self, word="v1.0.0", code=0):
        script = self.release / ".agents" / "setup" / "install.py"
        start = f"import sys, runpy; sys.platform = {self.platform!r}; sys.argv = sys.argv[1:]; "
        run = [sys.executable, "-I", "-c", f"{start}runpy.run_path(sys.argv[0])", str(script), word]
        environment = {"HOME": str(self.home), "PATH": "/nowhere"}
        done = subprocess.run(run, env=environment, capture_output=True, text=True)
        self.assertEqual(code, done.returncode, done.stderr)
        return done

    def read(self, name):
        return (self.home / name).read_text(encoding="utf-8")

    def put(self, name, text):
        path = self.home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def everything(self):
        files = (path for path in self.home.rglob("*") if path.is_file())
        return {path.relative_to(self.home).as_posix(): path.read_bytes() for path in files}


class Installing(Install):
    def test_each_agent_gets_the_rules_and_the_shared_files_are_in_place(self):
        done = self.install()
        self.assertEqual("", done.stderr)
        for name in RULE_FILES:
            with self.subTest(file=name):
                self.assertEqual(f"{BLOCK}\n", self.read(name))
        shared = ("PROMPTS.md", "hooks/intelligence-guard.py", SKILL)
        for name in (*shared, "setup/setup.sh", "setup/install.py"):
            with self.subTest(file=name):
                self.assertEqual((SHARED / name).read_text("utf-8"), self.read(f".agents/{name}"))
        self.assertEqual((SHARED / SKILL).read_text("utf-8"), self.read(f".claude/{SKILL}"))
        self.assertEqual("v1.0.0\n", self.read(".agents/setup/version"))

    def test_grok_build_reads_the_rules_once(self):
        self.put(GROK, f"Above.\n{BLOCK}\nMy own line.\n")
        self.install()
        self.assertEqual("Above.\nMy own line.\n", self.read(GROK))

    def test_a_second_run_changes_nothing(self):
        self.put(".claude/settings.json", '{"theme": "dark"}')
        self.install()
        first = self.everything()
        self.install()
        self.assertEqual(first, self.everything())

    def test_a_later_release_replaces_the_rules_and_keeps_the_text_around_them(self):
        name = RULE_FILES[0]
        self.put(name, "My own line.\n")
        self.install()
        self.put(name, f"Above.\n{self.read(name)}".replace("SEC-001", "SEC-OLD"))
        self.install()
        self.assertEqual(f"Above.\n{BLOCK}\n\nMy own line.\n", self.read(name))

    def test_a_later_release_takes_out_a_file_it_no_longer_has(self):
        folder = self.release / ".agents" / "skills" / "another"
        folder.mkdir()
        (folder / "SKILL.md").write_text("Another skill.\n", encoding="utf-8")
        self.put(".agents/skills/mine/SKILL.md", "My own skill.\n")
        self.install()
        shutil.rmtree(folder)
        self.install()
        self.assertFalse((self.home / ".agents/skills/another").exists())
        self.assertFalse((self.home / ".claude/skills/another").exists())
        self.assertEqual("My own skill.\n", self.read(".agents/skills/mine/SKILL.md"))

    def test_a_link_and_a_files_permissions_stay(self):
        self.put("dotfiles/rules.md", "My own line.\n")
        self.put(".claude/settings.json", "{}")
        (self.home / ".claude/settings.json").chmod(0o600)
        (self.home / RULE_FILES[0]).symlink_to(self.home / "dotfiles/rules.md")
        self.install()
        self.assertTrue((self.home / RULE_FILES[0]).is_symlink())
        self.assertIn(BLOCK, self.read("dotfiles/rules.md"))
        self.assertEqual(0o600, (self.home / ".claude/settings.json").stat().st_mode & 0o777)

    def test_another_copy_of_the_rules_is_reported(self):
        self.put(RULE_FILES[1], RULES)
        self.assertIn(f"{RULE_FILES[1]} holds a second copy", self.install().stdout)

    def test_a_block_that_lost_its_end_is_left_alone_and_reported(self):
        self.put(RULE_FILES[1], f"{START}\nMy own line.\n")
        done = self.install(code=1)
        self.assertIn(f"{RULE_FILES[1]} was left as it is", done.stderr)
        self.assertEqual(f"{START}\nMy own line.\n", self.read(RULE_FILES[1]))
        self.assertIn(BLOCK, self.read(RULE_FILES[0]))
        self.assertFalse((self.home / ".agents/setup/version").exists())


class OnAMac(Install):
    platform = "darwin"

    def test_an_agent_that_is_not_there_gets_no_folder(self):
        (self.home / ".codex").mkdir()
        self.assertIn("installed for Codex\n", self.install().stdout)
        folders = {name.split("/")[0] for name in self.everything()}
        self.assertEqual({".agents", ".codex"}, folders)

    def test_grok_build_gets_its_own_rules_until_claude_code_is_there(self):
        (self.home / ".grok").mkdir()
        self.install()
        self.assertEqual(f"{BLOCK}\n", self.read(GROK))
        (self.home / ".claude").mkdir()
        self.install()
        self.assertFalse((self.home / GROK).exists())
        self.assertIn(BLOCK, self.read(RULE_FILES[0]))

    def test_a_mac_without_any_agent(self):
        self.assertIn("installed for no agent yet", self.install().stdout)


class TurningOnTheGuard(Install):
    def command(self, agent):
        name, *keys = COMMANDS[agent]
        found = json.loads(self.read(name))
        for key in keys:
            found = found[key]
        return found

    def test_each_agents_command_runs_the_guard(self):
        self.install()
        bad = "git commit --no-verify -m x"
        call = {"tool_name": "Bash", "tool_input": {"command": bad}}
        calls = {
            **{agent: call for agent in ("claude", "codex", "copilot")},
            "antigravity": {"toolCall": {"name": "run_command", "args": {"CommandLine": bad}}},
            "grok": {"toolName": "Bash", "toolInput": {"command": bad}},
        }
        self.assertEqual(1, json.loads(self.read(COMMANDS["copilot"][0]))["version"])
        for agent, call in calls.items():
            with self.subTest(agent=agent):
                done = subprocess.run(
                    ["/bin/sh", "-c", self.command(agent)],
                    input=json.dumps({**call, "cwd": "/"}),
                    capture_output=True,
                    text=True,
                )
                if agent == "antigravity":
                    self.assertEqual("deny", json.loads(done.stdout)["decision"])
                else:
                    self.assertEqual(2, done.returncode)

    def test_claude_code_runs_it_for_the_tools_it_judges_and_no_others(self):
        self.install()
        (group,) = json.loads(self.read(COMMANDS["claude"][0]))["hooks"]["PreToolUse"]
        judged = "Bash PowerShell Read Grep Edit MultiEdit Write NotebookEdit mcp__github__x"
        for tool in (*judged.split(), "Agent", "Glob", "TodoWrite", "WebSearch"):
            with self.subTest(tool=tool):
                self.assertEqual(tool in judged, bool(re.search(group["matcher"], tool)))

    def test_other_hooks_and_settings_stay(self):
        mine = {"matcher": "Bash", "hooks": [{"type": "command", "command": "mine"}]}
        after = {"matcher": "Edit", "hooks": [{"type": "command", "command": "after"}]}
        for name in (".claude/settings.json", ".codex/hooks.json"):
            own = {"name": "Zoë", "hooks": {"PreToolUse": [mine], "Stop": [mine]}}
            with self.subTest(file=name):
                self.put(name, json.dumps(own))
                self.install()
                # The guard keeps its place when another hook follows it: Codex trusts it there.
                now = json.loads(self.read(name))
                now["hooks"]["PreToolUse"].append(after)
                self.put(name, json.dumps(now))
                self.install()
                self.assertEqual(now, json.loads(self.read(name)))
                self.assertIn("Zoë", self.read(name))
                self.assertEqual(mine, now["hooks"]["PreToolUse"][0])
                self.assertEqual([mine], now["hooks"]["Stop"])

    def test_a_settings_file_it_cannot_read_is_left_alone_and_reported(self):
        self.put(".codex/hooks.json", "{ // a comment\n}")
        done = self.install(code=1)
        self.assertIn(".codex/hooks.json was left as it is", done.stderr)
        self.assertEqual("{ // a comment\n}", self.read(".codex/hooks.json"))
        self.assertTrue((self.home / ".grok/hooks/intelligence.json").exists())
        self.assertFalse((self.home / ".agents/setup/version").exists())


class TakingItOut(Install):
    def test_a_machine_with_nothing_else_ends_up_without_our_files(self):
        self.install()
        self.install("remove")
        left = {name: json.loads(text) for name, text in self.everything().items()}
        self.assertEqual(
            {".claude/settings.json", ".codex/hooks.json", COMMANDS["antigravity"][0]}, set(left)
        )
        self.assertNotIn("guard", json.dumps(left))

    def test_what_somebody_else_wrote_stays(self):
        hook = {"matcher": "Bash", "hooks": [{"type": "command", "command": "mine"}]}
        own = {
            RULE_FILES[0]: "My own line.\n",
            ".claude/settings.json": json.dumps({"hooks": {"PreToolUse": [hook]}}, indent=2) + "\n",
            ".gemini/config/hooks.json": '{\n  "mine": {}\n}\n',
            ".agents/skills/mine/SKILL.md": "My own skill.\n",
            ".codex/hooks.json": "{ // a comment\n}",
        }
        for name, text in own.items():
            self.put(name, text)
        self.install(code=1)
        self.install("remove")
        self.assertEqual({name: text.encode() for name, text in own.items()}, self.everything())


class TheScript(unittest.TestCase):
    def test_it_parses_as_the_python_that_macos_carries(self):
        ast.parse(CODE, feature_version=(3, 9))


if __name__ == "__main__":
    unittest.main()
