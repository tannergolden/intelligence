"""Tests that hold the shared files in .agents/ to each other and to the page of reasons.

A rule is written in one file and explained in another, and an agent finds a prompt by a heading
that a rule names. Nothing breaks when one of them moves alone: an agent just stops finding it. So
these tests read the real files and compare them.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / ".agents" / "AGENTS.md"
PROMPTS = ROOT / ".agents" / "PROMPTS.md"
SKILLS = ROOT / ".agents" / "skills"
REASONS = ROOT / "docs" / "references" / "Rules.md"

RULE_ID = r"[A-Z]+-\d{3}"
BLANK = re.compile(r"\{\{[A-Z_]+\}\}")


def read(path):
    return path.read_text(encoding="utf-8")


def sections(text):
    """What each `## ` heading holds, by the heading, and nothing above the first one."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2], strict=True))


def ids_by_section(text, pattern):
    """The rule IDs a pattern finds in each section, leaving out the sections with none."""
    found = [re.findall(pattern, body, re.M) for body in sections(text).values()]
    return [ids for ids in found if ids]


def rules_by_section():
    return ids_by_section(read(RULES), rf"^- \*\*({RULE_ID})(?: \(linked only\))?:\*\*")


def prompt_names():
    return re.findall(r"^### (.+)$", read(PROMPTS), re.M)


def anchor(heading):
    """The link GitHub makes for a heading."""
    return "#" + re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


class Rules(unittest.TestCase):
    def test_every_rule_has_an_id_of_its_own(self):
        ids = [rule for section in rules_by_section() for rule in section]
        self.assertTrue(ids, "no rule was found")
        self.assertEqual(sorted(set(ids)), sorted(ids))

    def test_the_page_of_reasons_lists_the_same_rules_in_the_same_order(self):
        reasons = ids_by_section(read(REASONS), rf"^\| ({RULE_ID}) +\|")
        self.assertEqual(rules_by_section(), reasons)

    def test_every_rule_the_shared_files_name_exists(self):
        ids = {rule for section in rules_by_section() for rule in section}
        named = {
            (path.relative_to(ROOT).as_posix(), rule)
            for path in (ROOT / ".agents").rglob("*.md")
            for rule in re.findall(rf"\b{RULE_ID}\b", read(path))
        }
        self.assertEqual([], sorted(pair for pair in named if pair[1] not in ids))


class Prompts(unittest.TestCase):
    def test_the_matching_rule_names_every_prompt_by_its_heading(self):
        rules = " ".join(read(RULES).split())
        listed = re.search(r"The universal prompts: (.+?)\. (?:---|- \*\*)", rules)
        self.assertIsNotNone(listed, "WORK-011 lists no prompts")
        self.assertEqual(prompt_names(), listed.group(1).split(", "))

    def test_the_table_links_every_prompt_in_order(self):
        table = sections(read(PROMPTS))["🗺️ Find A Prompt"]
        rows = re.findall(r"^\| \[(.+?)\]\((#.+?)\)", table, re.M)
        self.assertEqual([(name, anchor(name)) for name in prompt_names()], rows)

    def test_only_the_first_prompt_has_a_blank_to_fill_in(self):
        blanks = {
            heading: BLANK.findall(body)
            for heading, body in sections(read(PROMPTS)).items()
            if BLANK.search(body)
        }
        self.assertEqual(["🎯 Use A Prompt By Name"], list(blanks))


class Skills(unittest.TestCase):
    def test_each_skill_stays_under_200_lines(self):
        lengths = {
            path.parent.name: len(read(path).splitlines()) for path in SKILLS.glob("*/SKILL.md")
        }
        self.assertTrue(lengths, "no skill was found")
        self.assertEqual({}, {name: count for name, count in lengths.items() if count >= 200})


if __name__ == "__main__":
    unittest.main()
