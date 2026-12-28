"""Put the shared files of one release where each agent on this machine looks for them.

setup.sh runs this from a release whose signature it has checked, and passes it that release's tag.
With `remove` in its place, this takes out what it put there. It changes only its own part of a file
that may hold somebody's own text or settings, and leaves a settings file that it can't read alone.
"""

import json
import pathlib
import shutil
import sys

HOME = pathlib.Path.home()
SHARED = HOME / ".agents"
GUARD = SHARED / "hooks/intelligence-guard.py"
START, END = "<!-- UNIVERSAL RULES: START -->", "<!-- UNIVERSAL RULES: END -->"
# Each agent's name, its folder, the programs that start it, and where it reads the rules.
AGENTS = (
    ("Claude Code", ".claude", ("claude",), ".claude/CLAUDE.md"),
    ("Codex", ".codex", ("codex",), ".codex/AGENTS.md"),
    ("Copilot", ".copilot", ("copilot",), ".copilot/copilot-instructions.md"),
    ("Antigravity", ".gemini", ("agy", "antigravity"), ".gemini/AGENTS.md"),
    ("Grok Build", ".grok", ("grok",), ".grok/AGENTS.md"),
)


def write(path, data):
    """Replace a file in one step, and keep a link and the file's permissions as they are."""
    path = path.resolve()
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fresh = path.with_name(f"{path.name}.new")
    fresh.write_bytes(data)
    if path.exists():
        shutil.copymode(path, fresh)
    fresh.replace(path)


def put_rules(path, rules):
    """Put the rules between two markers and keep the rest. Empty rules take the block out."""
    now = path.read_text("utf-8") if path.exists() else ""
    before, start, rest = now.partition(START)
    _, end, after = rest.partition(END)
    if start and not end:
        raise ValueError(f"it has lost the line {END}")
    if not start:
        before, after = "", f"\n\n{now}" if now else "\n"
    if "SEC-001" in before + after:
        print(f"universal rules: {path} holds a second copy of the rules, to take out by hand")
    if rules:
        write(path, f"{before}{START}\n\n{rules.strip()}\n\n{END}{after}".encode())
    elif start and (before + after).strip():
        write(path, f"{before}{after.lstrip()}".encode())
    elif start:
        path.unlink()


def guard_hooks():
    """What runs the guard before a tool, in the form that each agent's documentation gives.

    Each takes an agent's settings and changes them, and takes the guard out when `on` is false.
    """
    # Codex trusts one exact command, so the Python named in it must not depend on who runs this.
    system = pathlib.Path("/usr/bin/python3")
    command = f'"{system if system.exists() else shutil.which("python3")}" "{GUARD}"'
    hook = {"type": "command", "command": command, "timeout": 10}

    def in_a_list(matcher):
        def change(settings, on):
            groups = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
            # Codex also knows a hook it trusts by its place in the list.
            here = [place for place, group in enumerate(groups) if GUARD.name in json.dumps(group)]
            place = here[0] if here else len(groups)
            groups[place : place + 1] = [{"matcher": matcher, "hooks": [hook]}] if on else []

        return change

    def antigravity(settings, on):
        if on:
            groups = [{"matcher": "*", "hooks": [hook]}]
            settings.setdefault("intelligence", {})["PreToolUse"] = groups
        else:
            del settings["intelligence"]

    # The file is all ours for these two, so taking the guard out deletes it.
    def copilot(settings, _):
        entry = {"type": "command", "bash": command, "timeoutSec": 10}
        settings.update(version=1, hooks={"PreToolUse": [entry]})

    def grok(settings, _):
        settings.update(hooks={"PreToolUse": [{"hooks": [hook]}]})

    claude = "^(Agent|Task|Bash|PowerShell|Read|Grep|Edit|MultiEdit|Write|NotebookEdit|mcp__.*)$"
    return {
        ".claude": (".claude/settings.json", in_a_list(claude)),
        ".codex": (".codex/hooks.json", in_a_list("^(Agent|Bash|apply_patch|Edit|Write|mcp__.*)$")),
        ".copilot": (".copilot/hooks/intelligence.json", copilot),
        ".gemini": (".gemini/config/hooks.json", antigravity),
        ".grok": (".grok/hooks/intelligence.json", grok),
    }


def set_guard(name, change, on):
    path = HOME / name
    if not on and not (path.exists() and GUARD.name in path.read_text("utf-8")):
        return
    if not on and path.name == "intelligence.json":
        path.unlink()
        return
    settings = json.loads(path.read_text("utf-8")) if path.exists() else {}
    change(settings, on)
    write(path, (json.dumps(settings, indent=2, ensure_ascii=False) + "\n").encode())


def tidy(folder):
    """Delete a folder that is left empty, and each empty folder above it."""
    while folder != HOME and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def put_files(files):
    """Write these files, and delete what an earlier release put here and this one lacks."""
    kept = SHARED / "setup/files"
    before = kept.read_text("utf-8").splitlines() if kept.exists() else []
    for name, data in files.items():
        write(HOME / name, data)
    for name in set(before) - set(files):
        (HOME / name).unlink(missing_ok=True)
        tidy((HOME / name).parent)
    write(kept, "".join(f"{name}\n" for name in sorted(files)).encode())


def is_here(folder, programs):
    """Whether an agent is on this Mac. Elsewhere it gets its files in any case, since a cloud runs
    this before the agent has made its folder."""
    if sys.platform != "darwin":
        return True
    return (HOME / folder).is_dir() or any(shutil.which(program) for program in programs)


def set_agents(agents, rules):
    """Give each agent the rules and the guard, or take both out, and return what went wrong."""
    hooks, wrong = guard_hooks(), []
    for _, folder, _, file in agents:
        # Grok Build reads Claude Code's rules too, and would send them to its model twice.
        twice = folder == ".grok" and any(agent[1] == ".claude" for agent in agents)
        name, change = hooks[folder]
        steps = (
            (file, lambda file=file, twice=twice: put_rules(HOME / file, "" if twice else rules)),
            (name, lambda name=name, change=change: set_guard(name, change, bool(rules))),
        )
        for path, step in steps:
            try:
                step()
            except (AttributeError, OSError, TypeError, ValueError) as error:
                wrong.append(f"{HOME / path} was left as it is: {error}")
    return wrong


def install(version):
    release = pathlib.Path(__file__).resolve().parents[1]
    agents = [agent for agent in AGENTS if is_here(*agent[1:3])]
    names = ["PROMPTS.md", "hooks/intelligence-guard.py", "setup/install.py", "setup/setup.sh"]
    skills = [path for path in (release / "skills").rglob("*") if path.is_file()]
    names += [path.relative_to(release).as_posix() for path in skills]
    files = {f".agents/{name}": (release / name).read_bytes() for name in names}
    if any(agent[1] == ".claude" for agent in agents):
        # Claude Code is the one agent that doesn't look in ~/.agents/skills.
        files |= {
            name.replace(".agents", ".claude", 1): files[name]
            for name in files
            if "/skills/" in name
        }
    put_files(files)
    wrong = set_agents(agents, (release / "AGENTS.md").read_text("utf-8"))
    if not wrong:
        # Written last, so that whoever reads it knows the whole release is in place.
        write(SHARED / "setup/version", f"{version}\n".encode())
        names = ", ".join(agent[0] for agent in agents)
        print(f"universal rules: {version} is installed for {names or 'no agent yet'}")
    return wrong


def remove():
    wrong = set_agents(AGENTS, "")
    if not wrong:
        put_files({})
        shutil.rmtree(SHARED / "setup")
        tidy(SHARED)
        print("universal rules: removed")
    return wrong


wrong = remove() if sys.argv[1] == "remove" else install(sys.argv[1])
for line in wrong:
    print(f"universal rules: {line}", file=sys.stderr)
sys.exit(1 if wrong else 0)
