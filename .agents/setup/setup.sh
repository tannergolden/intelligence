#!/bin/sh
# Install the universal rules, the skill, the prompts and the guard for Codex, Antigravity, Copilot and
# Grok Build. Claude Code gets them from its plugin, so nothing of Claude Code's is touched.
#
# For a cloud agent, paste this whole file into the setup script of its environment. On a computer, run
# it as it is, and again for each release.
#
# It downloads one release, checks every file before it writes any, and keeps whatever else is in the
# files it writes to. It always exits 0, because a setup script that fails can stop the session. When
# the rules can't be installed, it leaves a notice in their place, so the agent says so before it works.

command -v python3 > /dev/null || { echo 'universal rules: not installed, python3 is missing' >&2; exit 0; }
python3 - <<'PY' || echo 'universal rules: the setup stopped early' >&2
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

VERSION = "v1.0.0"
# The SHA-256 of each file in that release, so a tag that is moved later changes nothing here.
FILES = """\
280ab773ec0fb5b6be6a25fb4f31244d9baa1a460a3ceade45cdd56fe75e5fc0  AGENTS.md
8013aa14ddeb3c047cceaf617a84cf233cca8b9b0851a2a5febdb403dcda06b2  PROMPTS.md
bc08f62afe6c4b1015e10b82013938d4df0235f3e3b1cc769fc21f7307031aaf  hooks/intelligence-guard.py
7635574a756fd8cb29cf2b13904467b230f7befeff8a44e7c8a58828178a2088  skills/follow-the-standards/SKILL.md
"""
SOURCE = "https://raw.githubusercontent.com/tannergolden/intelligence"
HOME = pathlib.Path.home()
GUARD = HOME / ".agents/hooks/intelligence-guard.py"
# Where each agent reads the rules that hold for every repository.
RULES = (
    ".codex/AGENTS.md",
    ".copilot/copilot-instructions.md",
    ".gemini/AGENTS.md",
    ".grok/AGENTS.md",
)
START, END = "<!-- UNIVERSAL RULES: START -->", "<!-- UNIVERSAL RULES: END -->"
NOTICE = f"""# The Universal Rules Are Missing

This machine could not install your user's universal rules. Before any work, tell your user so. Then
read the exact text of {SOURCE}/Release/.agents/AGENTS.md, not a summary, and follow it. If you can't
open it, stop and ask your user to paste the rules."""


def download(path, checksum):
    address = f"{SOURCE}/{VERSION}/.agents/{path}"
    call = ["curl", "-fsSL", "--retry", "2", "--max-time", "30", address]
    data = subprocess.run(call, check=True, stdout=subprocess.PIPE).stdout
    if hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError(f"{path} is not the file that was released")
    return data


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def put_rules(text, over_rules=True):
    """Put the text between two markers in each agent's file, and keep the rest of the file."""
    for name in RULES:
        path = HOME / name
        now = path.read_text("utf-8") if path.exists() else ""
        if "SEC-001" in now and not over_rules:
            continue
        before, start, rest = now.partition(START)
        _, end, after = rest.partition(END)
        if start and not end:
            raise ValueError(f"{path} has lost the line {END}")
        if not start:
            before, after = "", f"\n\n{now}" if now else "\n"
        write(path, f"{before}{START}\n\n{text.strip()}\n\n{END}{after}".encode())


def guard_hooks():
    """What runs the guard before a tool, in the form that each agent's documentation gives."""
    # Codex trusts one exact command, so the Python named in it must not depend on who runs this.
    system = pathlib.Path("/usr/bin/python3")
    command = f'"{system if system.exists() else shutil.which("python3")}" "{GUARD}"'
    hook = {"type": "command", "command": command, "timeout": 10}

    def codex(settings):
        groups = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
        # Codex also knows a hook it trusts by its place in the list.
        here = [place for place, group in enumerate(groups) if GUARD.name in json.dumps(group)]
        place = here[0] if here else len(groups)
        matcher = "^(Bash|apply_patch|Edit|Write|mcp__.*)$"
        groups[place : place + 1] = [{"matcher": matcher, "hooks": [hook]}]

    def antigravity(settings):
        groups = [{"matcher": "*", "hooks": [hook]}]
        settings.setdefault("intelligence", {})["PreToolUse"] = groups

    def copilot(settings):
        entry = {"type": "command", "bash": command, "timeoutSec": 10}
        settings.update(version=1, hooks={"PreToolUse": [entry]})

    def grok(settings):
        settings.update(hooks={"PreToolUse": [{"hooks": [hook]}]})

    return {
        ".codex/hooks.json": codex,
        ".copilot/hooks/intelligence.json": copilot,
        ".gemini/config/hooks.json": antigravity,
        ".grok/hooks/intelligence.json": grok,
    }


def main():
    lines = [line.split() for line in FILES.splitlines()]
    files = {path: download(path, checksum) for checksum, path in lines}
    put_rules(files.pop("AGENTS.md").decode())
    for path, data in files.items():
        write(HOME / ".agents" / path, data)

    failed = False
    for name, add in guard_hooks().items():
        path = HOME / name
        try:
            settings = json.loads(path.read_text("utf-8")) if path.exists() else {}
            add(settings)
        except (AttributeError, TypeError, ValueError) as error:
            print(f"universal rules: no guard in {path}: {error}", file=sys.stderr)
            failed = True
            continue
        write(path, (json.dumps(settings, indent=2) + "\n").encode())
    if not failed:
        # Written last, so that whoever reads it knows the whole release is in place.
        write(HOME / ".agents/setup/version", f"{VERSION}\n".encode())
        print(f"universal rules: {VERSION} is installed")


try:
    main()
except (OSError, ValueError, subprocess.CalledProcessError) as error:
    print(f"universal rules: {error}", file=sys.stderr)
    put_rules(NOTICE, over_rules=False)
PY
exit 0
