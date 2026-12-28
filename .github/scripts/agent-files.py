"""Check the files that tell AI agents how to work in a repository.

agent-files.yml runs this from the root of the repository that calls it. It reads the files Git
tracks and runs none of them. docs/distribution/Agent-Files.md says what each problem means.
"""

import os
import re
import subprocess
import sys
import unicodedata

# What every AGENTS.md says about the universal rules. The words come from a trial: agents without
# the rules opened this link each time, and passed over a softer sentence.
HEADING = "## 🤝 Universal Rules"
SECTION = """\
The owner's [universal rules]({link}) bind every agent here. If rule SEC-001 is not in your context
yet, read that file's exact text, not a summary, before you do anything else, and say so if you
cannot."""
RULES = ".agents/AGENTS.md"
LINK = "https://github.com/{home}/blob/Release/" + RULES
# Antigravity cuts a file at this many bytes, sooner than any other tool the owner uses. An agent
# also follows a long file less.
MOST_LINES, MOST_BYTES = 200, 24_000
# What one tool alone reads. With some of these there, that tool passes over AGENTS.md.
TOOL_FILES = {
    "agents.local.md",
    "agents.override.md",
    "claude.local.md",
    "claude.md",
    "copilot-instructions.md",
    "gemini.md",
    ".cursorrules",
}
TOOL_FOLDERS = {".claude", ".claude-plugin", ".codex", ".copilot", ".cursor", ".gemini", ".grok"}
SKILL = re.compile(r"\.agents/skills/([^/]+)/(.+)")
SKILL_NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
# Characters that Unicode counts as letters, marks or symbols, and that show nothing.
BLANK = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0}


def tracked():
    """Each path Git tracks, with whether it is a link."""
    listed = subprocess.run(["git", "ls-files", "-s", "-z"], check=True, capture_output=True).stdout
    entries = (entry.split("\t", 1) for entry in os.fsdecode(listed).split("\0") if entry)
    return {path: meta.startswith("120000") for meta, path in entries}


def is_hidden(text, at):
    """Whether the character there shows nothing, which can hide orders from whoever reviews it."""
    code, before = ord(text[at]), text[at - 1] if at else "\n"
    if code == 0x200D:  # joins two emoji into one, and has no use elsewhere here
        joined = before + text[at + 1 : at + 2]
        return not all(unicodedata.category(c) in ("So", "Sk") or c == "\ufe0f" for c in joined)
    if code in (0xFE0E, 0xFE0F):  # picks how one symbol looks
        return not (before in "#*0123456789" or unicodedata.category(before) in ("So", "Sm", "Po"))
    if 0xFE00 <= code <= 0xFE0D or 0xE0100 <= code <= 0xE01EF or code in BLANK:
        return True
    return text[at] not in "\t\n" and unicodedata.category(text[at]) in (
        *("Cc", "Cf", "Cn", "Co", "Cs"),
        *("Zl", "Zp"),
    )


def hidden_characters(path, text):
    """One problem for each line that holds any, since a hidden sentence can be hundreds long."""
    for number, line in enumerate(text.split("\n"), 1):
        codes = [f"U+{ord(c):04X}" for at, c in enumerate(line) if is_hidden(line, at)]
        if codes:
            named = ", ".join(sorted(set(codes))[:5])
            count = f"{len(codes)} character{'' if len(codes) == 1 else 's'}"
            yield path, number, f"holds {count} that nobody can see, to delete: {named}"


def universal_section(text, home, is_home):
    """What is wrong with the section that leads an agent to the universal rules, if anything."""
    link = RULES if is_home else LINK.format(home=home)
    lines = text.split("\n")
    places = [number for number, line in enumerate(lines, 1) if line.strip() == HEADING]
    if len(places) != 1:
        found = "has no" if not places else "has more than one"
        yield places[-1] if places else 0, f"{found} section '{HEADING}', which it needs once"
        return
    body = []
    for line in lines[places[0] :]:
        if re.match(r"#{1,2} |---\s*$", line):
            break
        body += line.split()
    if body != SECTION.format(link=link).split():
        want = " ".join(SECTION.format(link=link).split())
        yield places[0], f"its section '{HEADING}' has to say exactly this: {want}"


def fields(text):
    """The top-level fields between a skill's two `---` lines, or None without them."""
    lines = text.split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        return None
    found, name = {}, None
    for line in lines[1 : lines.index("---", 1)]:
        field = re.match(r"([A-Za-z][\w-]*):\s*(.*)", line)
        if field:
            name, value = field.groups()
            found[name] = "" if re.fullmatch(r"[|>][+-]?", value) else value.strip("\"'")
        elif name and line.startswith(" "):
            found[name] = f"{found[name]} {line.strip()}".strip()
    return found


def skill_problems(folder, text):
    found = fields(text)
    if found is None:
        yield 1, "has to start with its name and description between two '---' lines"
        return
    name, about = found.get("name", ""), found.get("description", "")
    if name != folder:
        yield 1, f"its name has to be that of its folder, {folder}"
    if not SKILL_NAME.fullmatch(name) or len(name) > 64:
        yield 1, "its name takes lowercase letters, digits and single hyphens, at most 64"
    if not 1 <= len(about) <= 1024:
        yield 1, f"its description takes 1 to 1,024 characters, and has {len(about):,}"


def problems(files, home, is_home):
    """Each problem as its path, its line (0 for the whole file) and what to do about it."""
    if "AGENTS.md" not in files:
        yield "AGENTS.md", 0, "is missing from the root, where every agent looks for it"
    for path in sorted(files):
        *folders, name = path.split("/")
        if name.lower() in TOOL_FILES or TOOL_FOLDERS & {folder.lower() for folder in folders}:
            yield path, 0, "is read by one tool alone. Put what it says in AGENTS.md or .agents/"
        if path == RULES and not is_home:
            yield path, 0, "would be a copy of the universal rules, which go stale. Link to them"
    skills = {match[1] for match in map(SKILL.fullmatch, files) if match}
    for folder in sorted(skills):
        if f".agents/skills/{folder}/SKILL.md" not in files:
            yield f".agents/skills/{folder}", 0, "is a skill without a SKILL.md"
    for path in sorted(files):
        if path != "AGENTS.md" and not path.startswith(".agents/"):
            continue
        if files[path]:
            yield path, 0, "is a link. Put the file itself there, since not every tool follows one"
            continue
        with open(path, "rb") as file:
            data = file.read()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            yield path, 0, "is not UTF-8 text, so nobody can review what an agent reads there"
            continue
        yield from hidden_characters(path, text)
        if path in ("AGENTS.md", RULES):
            lines = len(text.splitlines())
            if lines > MOST_LINES or len(data) > MOST_BYTES:
                size = f"{lines} lines and {len(data):,} bytes"
                most = f"{MOST_LINES} lines and {MOST_BYTES:,} bytes"
                yield path, 0, f"has {size}, over the most an agent reliably reads: {most}"
        if path == "AGENTS.md":
            yield from ((path, *problem) for problem in universal_section(text, home, is_home))
        skill = SKILL.fullmatch(path)
        if skill and skill[2] == "SKILL.md":
            yield from ((path, *problem) for problem in skill_problems(skill[1], text))


def escaped(value, more=()):
    """A value a workflow command prints as it is, on one line."""
    for character in ("%", "\r", "\n", *more):
        value = value.replace(character, f"%{ord(character):02X}")
    return value


def cell(value):
    """Text from the repository, as it is, in one cell of a summary's table."""
    value = " ".join(value.split())
    return re.sub(r"([\\`*_{}\[\]<>|#~&])", r"\\\1", value)


def main():
    home = os.environ["RULES_REPOSITORY"]
    files = tracked()
    found = list(problems(files, home, os.environ["REPOSITORY"].lower() == home.lower()))
    for path, line, message in found:
        at = f",line={line}" if line else ""
        shown = os.fsencode(path).decode("utf-8", "replace")
        title = f"file={escaped(shown, ':,')}{at},title=Agent files"
        print(f"::error {title}::{escaped(f'{shown} {message}')}")
    count = f"{len(found)} problem{'' if len(found) == 1 else 's'}" if found else "no problems"
    summary = [f"### {'❌' if found else '✅'} Agent files: {count}", ""]
    if found:
        summary += ["| File | Line | Problem |", "| --- | ---: | --- |"]
        for path, line, message in found[:50]:
            shown = os.fsencode(path).decode("utf-8", "replace")
            summary.append(f"| {cell(shown)} | {line or ''} | {cell(message)} |")
        if len(found) > 50:
            summary += ["", f"The log lists {len(found) - 50} more."]
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as file:
        file.write("\n".join(summary) + "\n")
    print(f"Agent files: {count}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
