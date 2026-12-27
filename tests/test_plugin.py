"""Tests for the marketplace file that offers `.agents/` to Claude Code as a plugin.

Claude Code installs the folder as it was at the tag named there. A wrong folder or a branch in its
place still installs, and hands every session the wrong rules or unreleased ones.
"""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text("utf-8"))


class ThePlugin(unittest.TestCase):
    def setUp(self):
        (self.plugin,) = MARKETPLACE["plugins"]
        self.source = self.plugin["source"]

    def test_it_is_the_folder_that_holds_the_rules_the_skill_and_the_hooks(self):
        folder = ROOT / self.source["path"]
        for part in ("AGENTS.md", "hooks/hooks.json", "skills/follow-the-standards/SKILL.md"):
            with self.subTest(part=part):
                self.assertTrue((folder / part).is_file())

    def test_it_comes_from_a_release_and_never_a_branch(self):
        self.assertRegex(self.source["ref"], r"^v\d+\.\d+\.\d+(-rc\.\d+)?$")

    def test_it_names_no_version_so_that_a_moved_tag_is_an_update(self):
        self.assertNotIn("version", self.plugin)

    def test_the_guard_knows_the_plugin_by_its_name(self):
        guard = (ROOT / ".agents" / "hooks" / "intelligence-guard.py").read_text("utf-8")
        self.assertIn(f'"{self.plugin["name"]}@{MARKETPLACE["name"]}"', guard)


if __name__ == "__main__":
    unittest.main()
