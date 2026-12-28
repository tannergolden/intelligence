#!/usr/bin/env python3
"""Block the few tool calls the universal rules forbid outright, before they run.

An agent follows written rules most of the time, and a few of them guard against damage nobody can
take back. Each tool's pre-tool hook hands this script the call it is about to make, as JSON on
standard input. The script denies the call, with a reason and what to do instead, or stays silent
and leaves the decision to the tool's own permissions. It never allows a call and never asks.

It blocks, by the rule behind each:

- SEC-001: a credential written into a command, a file or a message, and a credential store in the
  home folder read, copied or printed
- SEC-004: a download that a shell or an interpreter would run before anyone reads it, and a package
  installed from a registry named only in the command
- GIT-001: a commit whose author, or whose sign-off, would be an AI
- OPS-001: a push that forces, deletes, or goes straight to a protected branch, and a merge of a
  pull request, whether through git, `gh`, GitHub's API or a GitHub tool
- OPS-003: what nobody can bring back: uncommitted work, stashes and history dropped through git, a
  root, home or repository folder deleted, a disk, a database or cloud resources erased, and
  settings changed or things deleted on GitHub
- OPS-004: a git command that skips the repository's hooks, with `--no-verify`, a setting of
  `core.hooksPath` for that one command, or a variable that tells a hook manager to stand aside, and
  a change that takes out this guard or switches off the hooks that run it
- OPS-005: a push of every branch or every tag at once, which publishes more than anyone asked for
- WORK-008: a helper agent started above high effort, or on a model more than one tier above the
  session's own or two below, unless the brief says that the user asked for it

It reads a line the way a shell on macOS or Linux would, and again the way PowerShell and `cmd` do,
for the deletes, login files and downloads that those spell their own way.

It is a seatbelt, not a sandbox: it catches the honest mistake, and a determined workaround gets
past it. It needs only the standard library of the Python 3.9 that macOS carries, and it makes no
network call.

Try one command by hand, which never runs it:

    python3 intelligence-guard.py --command 'git commit --no-verify'
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

# Where each tool keeps the parts of a call. Claude Code, Codex and Copilot's PascalCase events use
# the first key, and Copilot's camelCase events and Grok Build another. Antigravity nests the name
# and the arguments, which unwrap() lifts out.
TOOL_KEYS = ("tool_name", "toolName")
INPUT_KEYS = ("tool_input", "toolInput", "toolArgs")
PATH_KEYS = {
    *("AbsolutePath", "Path", "absolute_path", "filePath", "file_path", "path", "paths"),
    *("target_file", "TargetFile"),
}
OLD_TEXT_KEYS = {"Target", "TargetContent", "oldString", "old_str", "old_string"}
NEW_TEXT_KEYS = ("Replacement", "ReplacementContent", "newString", "new_str", "new_string")
CONTENT_KEYS = ("CodeContent", "Content", "content", "contents", "file_text")
READING_TOOL = re.compile(r"read|view|grep|search|cat|open", re.I)
COMMAND_KEYS = ("command", "CommandLine", "cmd")
PATCH = "*** Begin Patch"  # how the patch starts that Codex sends where a command would be

# The tools that start a helper agent, and what each calls the helper's effort level.
STARTS_HELPER = re.compile(r"(?:^|[._])(?:agent|task|spawn_agent|spawn_subagent)$", re.I)
EFFORT_KEYS = ("effort", "reasoning_effort", "reasoningEffort")
TOO_MUCH_EFFORT = {"xhigh", "max", "ultra"}
ASKED_FOR = "asked for by the user"
# The sizes of model each maker sells, from the strongest to the lightest. A name missing here is
# never judged, so a model that comes out later passes until it is added.
TIERS = (("fable", "opus", "sonnet", "haiku"), ("astra", "sol", "luna"))

# Programs that run another command, with the flags of theirs that take a value.
WRAPPERS = {
    "sudo": {"-u", "-g", "-C", "-D", "-h", "-p", "-r", "-t", "-U"},
    "doas": {"-u", "-C"},
    "env": {"-u", "-C", "-S"},
    "command": set(),
    "builtin": set(),
    "exec": {"-a"},
    "nohup": set(),
    "time": set(),
    "nice": {"-n"},
    "ionice": {"-c", "-n", "-p"},
    "timeout": {"-s", "-k"},
    "xargs": {"-I", "-n", "-L", "-P", "-d", "-E", "-s", "-a"},
    "stdbuf": {"-i", "-o", "-e"},
    "caffeinate": set(),
}
# The words of the shell's own that a command may follow, as in `if true; then git push; fi`.
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "coproc"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish"}
MAX_NESTING = 4  # commands inside commands, deeper than any honest line goes

# Shell operators, longest first. The tokenizer returns a run of punctuation, such as `((` or `(<`,
# as one token, and these split it.
OPERATORS = (
    *("&>>", "<<<", "&&", "||", "|&", ";;", "<<", ">>", "&>", ">|", "<>", "<&", ">&", "<(", ">("),
    *("(", ")", ";", "&", "|", "<", ">", "\n"),
)
PUNCTUATION = "();<>|&\n"
SEPARATORS = {";", "&&", "||", "|", "&", "\n", "(", ")", "|&", ";;", "{", "}", "<(", ">("}
REDIRECTIONS = {">", ">>", ">|", "&>", "&>>", "<>", "<", "<<<", ">&", "<&"}
HEREDOC = re.compile(r"(?<!<)<<(-?)[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
DURATION = re.compile(r"\d+(\.\d+)?[smhd]?")  # what `timeout` takes before its command

# git's own options that take a value in the next word.
GIT_VALUED = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
# The options of git's commands that take a value, which may be any text: the long ones, which mean
# the same in each command here, and the short ones of each command, as `git <command> -h` lists
# them. Those in ATTACHED take one only in the same word, as in `-uno` and `-Skey`.
LONG_VALUED = {
    *("--author", "--cleanup", "--date", "--exclude", "--exec", "--file", "--fixup"),
    *(
        "--into-name",
        "--mainline",
        "--message",
        "--onto",
        "--orphan",
        "--source",
        "--pathspec-from-file",
        "--push-option",
    ),
    *("--receive-pack", "--reedit-message", "--repo", "--reuse-message", "--server-option"),
    *("--squash", "--strategy", "--strategy-option", "--template", "--trailer", "--upload-pack"),
}
SHORT_VALUED = {
    "am": "Cp",
    "branch": "u",
    "checkout": "bB",
    "cherry-pick": "mX",
    "clean": "e",
    "commit": "mFCct",
    "merge": "mFsX",
    "pull": "sXo",
    "push": "o",
    "rebase": "CxsX",
    "restore": "sU",
    "revert": "mX",
    "stash": "m",
    "switch": "cC",
}
ATTACHED = {"am": "S", "cherry-pick": "S", "commit": "uS", "merge": "S", "pull": "rSj"}
ATTACHED |= {"rebase": "rS", "revert": "S"}
# The commands whose `-s` signs off. For `git merge` it picks a strategy.
SHORT_SIGNOFF = {"am", "cherry-pick", "commit", "revert"}

# The options that give a commit the author of the one it replaces or copies.
KEEPS_AUTHOR = ("--amend", "-C", "--reuse-message", "-c", "--reedit-message")

# The branches the standards protect, beside the default branch each remote names.
PROTECTED = {"Experimental", "Development", "Preview", "Release", "main", "master"}

# Who an author or a sign-off must never be: an AI company's address for its tool, or a name that is
# only an AI tool's, so a person named Claude passes with a surname. A Co-Authored-By trailer is
# never checked, since that is where the rules want the model named.
AI_ADDRESS = re.compile(
    r"(no-?reply|[\w-]*(claude|codex|agent|bot|grok|devin)[\w-]*)"
    r"@([\w-]+\.)*(anthropic|openai|cursor|x|devin)\.(com|ai)",
    re.I,
)
AI_NAME = re.compile(
    r"(github )?"
    r"(claude|anthropic|codex|chatgpt|openai|copilot|gemini|antigravity|cursor|grok|devin)"
    r"([ -](code|cli|agent|ai|build|bot|swe|opus|sonnet|haiku|gpt|integration|[\d.]+))*(\[bot\])?",
    re.I,
)
SIGNOFF = re.compile(r"^\W*signed-off-by\s*[:=]\s*(.+)$", re.I | re.M)

# The options of `gh`, and of `gh api`, that take a value in the next word.
GH_VALUED = {
    *("-R", "--repo", "--hostname", "-X", "--method", "-H", "--header", "-f", "--raw-field"),
    *("-F", "--field", "--input", "-q", "--jq", "-t", "--template", "--cache", "-p", "--preview"),
    *("-b", "--body", "--body-file", "-A", "--author-email", "--match-head-commit", "--subject"),
    *("--branch", "-s", "--source"),
}
# The addresses in GitHub's API that merge a pull request, and that hold a branch or a tag.
API_MERGE = re.compile(r"/pulls/[^/\s]+/(\S+/)?(auto_)?merge\b")
API_REF = re.compile(r"/git/refs/(heads|tags)/([^\s?]+)")
# The parts of `gh` that change a repository's settings or delete what stays deleted. The API's
# addresses for the same, and those a DELETE only takes something off, as a label off an issue.
GH_LASTING = {
    *(("repo", "archive"), ("repo", "delete"), ("repo", "edit"), ("repo", "rename")),
    *(("secret", "delete"), ("secret", "remove"), ("secret", "set")),
    *(("variable", "delete"), ("variable", "remove"), ("variable", "set")),
    *(("release", "delete"), ("release", "delete-asset"), ("issue", "delete"), ("label", "delete")),
    *(("run", "delete"), ("workflow", "disable"), ("codespace", "delete")),
}
API_SETTINGS = re.compile(
    r"^/repos/[^/]+/[^/]+/?$|^/(repos|orgs)/.*/(protection|rulesets|secrets|variables|collaborators"
    r"|hooks|environments|permissions)\b"
)
API_TAKES_OFF = re.compile(
    r"/issues/\d+/(labels|assignees|lock)\b|/requested_reviewers\b|/reactions/|/subscription\b"
)
GRAPHQL_MERGE = re.compile(r"\b(mergePullRequest|enablePullRequestAutoMerge|mergeBranch)\b")
# The folders whose loss takes a system, a home or every project with it.
ROOTS = {
    *("/", "/Applications", "/Library", "/System", "/Users", "/Volumes", "/bin", "/boot", "/dev"),
    *("/etc", "/home", "/lib", "/opt", "/private", "/root", "/sbin", "/usr", "/var"),
}
DATABASES = {
    *("cockroach", "duckdb", "mariadb", "mongosh", "mysql", "psql", "sqlcmd", "sqlite3"),
}
DATABASE_DROP = re.compile(
    r"\b(drop\s+(database|schema|table)|truncate\s+(table\s+)?\w|dropDatabase)", re.I
)
DATABASE_TASK = re.compile(r"db:(drop|purge|reset)(:\w+)?")
# The words that make each of these programs delete what it runs in the cloud, or the data in it.
CLOUD = {
    "aws": r"(delete|deregister|remove|terminate)-\S+|s3 rb|s3 rm .*--recursive",
    "az": r"delete",
    "docker": r"volume (rm|prune)|system prune .*--volumes|compose .*down .*(-v|--volumes)",
    "doctl": r"delete",
    "fly": r"destroy",
    "flyctl": r"destroy",
    "gcloud": r"delete",
    "helm": r"uninstall|delete",
    "heroku": r"apps:destroy|pg:reset",
    "kubectl": r"delete",
    "pulumi": r"destroy",
    "supabase": r"db reset|projects delete",
    "terraform": r"destroy|apply .*-destroy",
    "tofu": r"destroy|apply .*-destroy",
    "vercel": r"rm|remove",
}

# Credentials with a shape of their own, by the name a denial gives them. It never repeats one.
CREDENTIALS = {
    "a GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{36,255}|github_pat_\w{60,255})\b",
    "an Anthropic key": r"\bsk-ant-[\w-]{32,}",
    "an OpenAI key": r"\bsk-(proj|svcacct|admin)-[\w-]{40,}",
    "an xAI key": r"\bxai-[A-Za-z0-9]{60,}",
    "an AWS access key": r"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "a Slack token": r"\bxox[abposr]-[0-9A-Za-z-]{20,}",
    "a Google API key": r"\bAIza[\w-]{35}\b",
    "a Stripe live key": r"\b[rs]k_live_[0-9A-Za-z]{24,}",
    "an npm token": r"\bnpm_[A-Za-z0-9]{36}\b",
    "a PyPI token": r"\bpypi-AgEIcHlwaS5vcmc[\w-]{50,}",
    "a GitLab token": r"\bglpat-[\w-]{20,}",
    "a Hugging Face token": r"\bhf_[A-Za-z0-9]{34,}\b",
    "a private key": r"-----BEGIN ([A-Z0-9]+ )*PRIVATE KEY-----[\s\\nr\"']*[A-Za-z0-9+/]{40}",
}
CREDENTIALS = {name: re.compile(shape) for name, shape in CREDENTIALS.items()}
FEWEST_CHARACTERS = 10  # a made-up key, as `ghp_xxxx`, repeats itself, and a real one does not

# The files in the home folder that hold a login, and the folders that hold those files.
STORE = re.compile(
    r"\.ssh/(?!config|known_hosts|authorized_keys|environment$|rc$|conf\.d|hosts\.d|.*\.pub$).+"
    r"|\.aws/(credentials|(sso|cli)/cache/.+)|\.azure/(msal_|accessTokens|service_principal).*"
    r"|\.config/gcloud/((application_default_)?credentials\..+|access_tokens.*|legacy_cred.+)"
    r"|\.config/(gh/hosts\.yml|git/credentials)|\.gnupg/private-keys-v1\.d/.+|\.docker/config\.json"
    r"|\.(netrc|git-credentials|pypirc|npmrc|vault-token)|\.(cargo|gem|terraform\.d)/credentials.*"
    r"|\.kube/config|\.codex/auth\.json|\.claude/\.credentials\.json|\.gemini/oauth_creds\.json"
)
STORE_FOLDERS = {
    *(".ssh", ".aws", ".azure", ".gnupg/private-keys-v1.d", ".kube", ".docker"),
    *(".config/gh", ".config/gcloud", ".config/git"),
}
# The programs that show a file, those whose first operand is a pattern, and those that copy.
SHOWS = {
    *("bat", "base64", "cat", "cut", "diff", "head", "hexdump", "less", "more", "nl", "od", "sort"),
    *("strings", "tac", "tail", "tee", "xxd"),
}
SEARCHES = {"ag", "awk", "egrep", "fgrep", "gawk", "grep", "jq", "rg", "sed", "yq"}
COPIES = {"cp", "install", "rsync", "scp"}
COPY_VALUED = {"-e", "-F", "-i", "-J", "-l", "-o", "-P", "-S", "--exclude", "--include", "--rsh"}
ARCHIVES = {"7z", "bsdtar", "gtar", "tar", "zip"}
PRINTS_LOGIN = re.compile(
    r"gh auth (token|status .*(-t|--show-token))|git credential(-\S+)? (fill|get)"
    r"|aws .*configure (export-credentials|get \S*(secret_access_key|session_token))"
    r"|gcloud .*auth .*print-(access|identity)-token|az account get-access-token"
    r"|security find-(generic|internet)-password .*-[gw]|kubectl .*config view .*--raw"
)

# What downloads, and what runs a file or its input as code, with the options that hand it the code
# itself. A module, as in `python3 -m json.tool`, counts as code too: the input stays data.
DOWNLOADERS = {"curl", "fetch", "http", "https", "wget", "xh"}
DOWNLOAD_HINT = re.compile(r"\b(curl|fetch|https?|wget|xh)\b")
RUNNER = re.compile(
    r"(ba|da|z|k|a|fi)?sh|(python|pypy|perl|ruby|php|lua)[\d.]*|node|eval|source|\."
)
INLINE = {"lua": "e", "node": "ep", "perl": "eE", "php": "rBRE", "python": "cm", "pypy": "cm"}
INLINE |= {"ruby": "e"}
RUNNER_VALUED = {"-o", "+o", "-O", "+O", "-W", "-X"}

# The package tools, the options that name a registry for each, and the registries each uses anyway.
NODE_OPTIONS = ("--registry",)
PYTHON_OPTIONS = ("--index-url", "-i", "--extra-index-url", "--index", "--default-index")
REGISTRY_OPTIONS = {
    **dict.fromkeys(("bun", "npm", "pnpm", "yarn"), NODE_OPTIONS),
    **dict.fromkeys(("pip", "pip3", "pipx", "uv"), PYTHON_OPTIONS),
    "cargo": ("--index", "--registry"),
    "gem": ("--source", "-s"),
}
REGISTRY_VARIABLE = re.compile(
    r"(npm_config|yarn|bun_config)_registry|(pip|uv)_((extra|default)_)?index(_url)?", re.I
)
INSTALLS = {"a", "add", "ci", "i", "install", "lock", "sync"}
USUAL_REGISTRY = re.compile(
    r"([\w.-]+=)?https://(registry\.(npmjs\.org|yarnpkg\.com)|pypi\.org/simple|rubygems\.org)/?"
    r"|crates-io"
)

# A line for PowerShell or `cmd`, where a backslash parts folders and quotes nothing: its words, the
# names of the home folder, and the folders whose loss takes a system or a home with it.
WINDOWS_WORD = re.compile(r"""&&|\|\||[;&|()\n]|(?:"[^"]*"?|'[^']*'?|[^\s;&|()"'])+""")
WINDOWS_HOME = re.compile(
    r"^(\$\{?(env:)?(home|userprofile)\}?|%userprofile%|%homedrive%%homepath%)(?=/|$)", re.I
)
WINDOWS_ROOT = re.compile(
    r"([a-z]:|%systemdrive%|\$\{?env:systemdrive\}?)"
    r"(/(users|windows|program files( \(x86\))?))?(/\*?)?|/[a-z](/\*?)?",
    re.I,
)
WINDOWS_CD = {"cd", "chdir", "pushd", "set-location", "sl"}
WINDOWS_DELETES = {"del", "erase", "rd", "remove-item", "ri", "rm", "rmdir"}
WINDOWS_SHOWS = {"cat", "gc", "get-content", "more", "select-string", "sls", "type"}
WINDOWS_COPIES = {"copy", "copy-item", "cp", "cpi", "move", "move-item", "robocopy", "xcopy"}
WINDOWS_FETCHES = {"curl", "invoke-restmethod", "invoke-webrequest", "irm", "iwr", "wget"}
WINDOWS_QUOTED = re.compile(r""""(\\.|[^"\\])*"?|'[^']*'?""")
WINDOWS_FETCH = re.compile(
    r"\b(curl|invoke-restmethod|invoke-webrequest|irm|iwr|wget)\b|\.(downloadstring)\b", re.I
)
WINDOWS_RUNS_PIPED = re.compile(r"\|\s*(iex|invoke-expression)\b", re.I)
WINDOWS_RUNS = re.compile(r"(?:^|[&({=])\s*(iex|invoke-expression)\b", re.I)

# The guard's own files, from the home folder on, and the script that keeps them at the latest
# release. Then the settings that run it, with what in them names it and what switches it off.
GUARD_FILE = re.compile(
    r"\.agents/(hooks/intelligence-guard\.py|setup/(install\.py|setup\.sh))"
    r"|\.(copilot|grok)/hooks/intelligence\.json"
)
HOOK_SETTINGS = re.compile(
    r"(.*/)?\.(claude/settings(\.local)?\.json|codex/(config\.toml|hooks\.json)|copilot/.+\.json"
    r"|gemini/config/hooks\.json|grok/hooks/.+\.json|agents/hooks\.json|github/hooks/.+\.json)"
)
GUARD_HOMES = (
    *(".agents/hooks/intelligence-guard.py", ".copilot/hooks/intelligence.json"),
    *(".claude/settings.json", ".codex/hooks.json", ".gemini/config/hooks.json"),
    *(".grok/hooks/intelligence.json", ".agents/setup/setup.sh"),
)
NAMES_GUARD = re.compile(r"intelligence-guard")
TURNS_OFF = re.compile(
    r'"disableAllHooks"\s*:\s*true|"intelligence"\s*:\s*\{[^{}]*"enabled"\s*:\s*false'
    r"|^[ \t]*(features\.)?hooks\s*=\s*false",
    re.M,
)
REMOVES = {"mv", "rm", "shred", "trash", "unlink"}

# The variables that tell a hook manager to stand aside, with the values that do. None means any.
HOOK_SWITCHES = {
    "HUSKY": {"0", "false"},
    "HUSKY_SKIP_HOOKS": None,
    "LEFTHOOK": {"0", "false"},
    "SKIP": None,
}


def program_in(word: str) -> str:
    """The program a word names, without its folder and without the `.exe` it has on Windows."""
    return re.sub(r"(?i)\.exe$", "", re.split(r"[/\\]", word)[-1])


@dataclasses.dataclass(frozen=True)
class Denial:
    """Why a call is denied: the rule, what is wrong with the call, and what to do instead."""

    rule: str
    problem: str
    instead: str

    def __str__(self) -> str:
        return f"The guard blocked this ({self.rule}): {self.problem}. {self.instead}."


@dataclasses.dataclass(frozen=True)
class Call:
    """One tool call, in the same shape whichever tool made it."""

    tool: str
    arguments: dict
    folder: Path
    model: str = ""  # the session's own, which Claude Code and Codex send along


@dataclasses.dataclass(frozen=True)
class Command:
    """One simple command: its words, the variables set for it alone, and the folder it runs in."""

    words: list[str]
    variables: dict[str, str]
    folder: Path
    inputs: tuple[str, ...] = ()  # the files it reads through `<`
    outputs: tuple[str, ...] = ()  # and those it writes through `>` or `>>`

    @property
    def program(self) -> str:
        return program_in(self.words[0])


@dataclasses.dataclass(frozen=True)
class Git:
    """One git command: its `-c` settings, its subcommand, and that one's options and operands."""

    settings: dict[str, str]
    subcommand: str
    options: dict[str, list[str]]  # each option given, with the values it was given
    operands: list[str]
    variables: dict[str, str]
    folder: Path

    def has(self, *options: str) -> bool:
        return any(option in self.options for option in options)

    def ask(self, *question: str) -> str:
        """The answer to one local question to git, or nothing where there is no repository."""
        try:
            done = subprocess.run(
                ["git", "-C", str(self.folder), *question],
                capture_output=True,
                text=True,
                timeout=1,
            )
        except (OSError, subprocess.SubprocessError):
            return ""
        return done.stdout.strip() if done.returncode == 0 else ""

    def branch(self) -> str:
        return self.ask("symbolic-ref", "--quiet", "--short", "HEAD")


# --- Reading a tool's message ---------------------------------------------------------------------


def value_of(mapping: dict, keys: tuple[str, ...]) -> object:
    """The value under the first of these keys the mapping has, or None."""
    return next((mapping[key] for key in keys if key in mapping), None)


def unwrap(payload: dict) -> dict:
    """The payload with Antigravity's nested call brought up to where the other tools keep it."""
    nested = payload.get("toolCall")
    if not isinstance(nested, dict):
        return payload
    return {**payload, "toolName": nested.get("name"), "toolInput": nested.get("args")}


def read_call(payload: dict) -> Call:
    """The call inside a payload from any of the tools."""
    payload = unwrap(payload)
    arguments = value_of(payload, INPUT_KEYS)
    if isinstance(arguments, str):  # Copilot's camelCase events may send them as JSON text
        try:
            arguments = json.loads(arguments)
        except ValueError:
            arguments = {"command": arguments}
    return Call(
        tool=str(value_of(payload, TOOL_KEYS) or ""),
        arguments=arguments if isinstance(arguments, dict) else {},
        folder=Path(str(payload.get("cwd") or os.getcwd())),
        model=str(payload.get("model") or ""),
    )


def command_line(call: Call) -> str | None:
    """The shell line a call would run, or None when it runs none."""
    line = value_of(call.arguments, COMMAND_KEYS)
    if isinstance(line, list):  # a program and its arguments, quoted into the line they stand for
        return shlex.join(str(word) for word in line)
    if not isinstance(line, str) or line.lstrip().startswith(PATCH):
        return None
    return line


# --- Reading a shell line -------------------------------------------------------------------------


def without_heredocs(line: str) -> str:
    """The line without the bodies of its here-documents, which are data and not commands."""
    kept: list[str] = []
    waiting: list[tuple[str, bool]] = []  # each delimiter still open, and whether tabs may lead it
    for row in line.split("\n"):
        if waiting:
            delimiter, may_be_indented = waiting[0]
            if (row.lstrip("\t") if may_be_indented else row).rstrip() == delimiter:
                waiting.pop(0)
            continue
        kept.append(row)
        waiting.extend((found[3], found[1] == "-") for found in HEREDOC.finditer(row))
    return "\n".join(kept)


def tokens(line: str) -> list[str]:
    """The words and operators of a shell line, with the quotes taken off."""
    lexer = shlex.shlex(line, posix=True, punctuation_chars=PUNCTUATION)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        return split_backticks([part for token in lexer for part in operators(token)])
    except ValueError:  # an odd quote, as in a comment: plain words still find most mistakes
        return re.sub(r"\|\||&&|[;|\n]", " ; ", line).split()


def operators(token: str) -> list[str]:
    """A run of punctuation as the operators it holds: `(<` is `(` and then `<`."""
    if not token or token.strip(PUNCTUATION):
        return [token]
    parts = []
    while token:
        parts.append(next(operator for operator in OPERATORS if token.startswith(operator)))
        token = token[len(parts[-1]) :]
    return parts


def split_backticks(words: list[str]) -> list[str]:
    """The words with each unquoted substitution in backticks written as `$(` and `)`.

    A quoted substitution stays inside one word, and substitutions() finds it there. An unquoted one
    is split at its spaces, so one word opens it and a later one closes it.
    """
    halves = [index for index, word in enumerate(words) if word.count("`") % 2]
    if len(halves) % 2:  # one has no partner, so it is text
        return words
    split = []
    for index, word in enumerate(words):
        if index in halves:
            before, _, after = word.rpartition("`")
            opens = halves.index(index) % 2 == 0
            split.extend([f"{before}$", "(", after] if opens else [before, ")", after])
        else:
            split.append(word)
    return [word for word in split if word]


def substitutions(word: str) -> list[str]:
    """The commands inside `$( )` and backticks in one word."""
    found = re.findall(r"`([^`]*)`", word)
    start = word.find("$(")
    while start != -1:
        depth, end = 1, start + 2
        while end < len(word) and depth:
            depth += {"(": 1, ")": -1}.get(word[end], 0)
            end += 1
        found.append(word[start + 2 : end if depth else end - 1])
        start = word.find("$(", end)
    return found


def moved(folder: Path, to: str) -> Path:
    """The folder `cd` or `git -C` leads to from this one."""
    return folder / os.path.expandvars(os.path.expanduser(to))


def commands_in(line: str, folder: Path, nesting: int = 0) -> list[Command]:
    """Every simple command a shell line would run, those inside other commands included."""
    if nesting > MAX_NESTING:
        return []
    found: list[Command] = []
    words: list[str] = []
    outside: list[Path] = []  # the folder to go back to where each open bracket closes
    for token in [*tokens(without_heredocs(line)), ";"]:
        if token in SEPARATORS:
            commands = opened(words, folder, nesting)
            found.extend(commands)
            if (
                "cd" in words and commands and commands[0].words[0] == "cd"
            ):  # it moves the commands after it
                target = [word for word in commands[0].words[1:] if not word.startswith("-")]
                folder = moved(folder, target[0] if target else "~")
            if token.endswith("("):
                outside.append(folder)
            elif token == ")" and outside:
                folder = outside.pop()
            words = []
            continue
        for inner in substitutions(token):
            found.extend(commands_in(inner, folder, nesting + 1))
        words.append(token)
    return found


def opened(words: list[str], folder: Path, nesting: int) -> list[Command]:
    """One command without its wrappers, or the commands it hands to `sh -c` or `eval`."""
    inputs = tuple(each for sign, each in zip(words, words[1:]) if sign == "<")
    outputs = tuple(each for sign, each in zip(words, words[1:]) if re.match("&?>[>|]?$", sign))
    command = unwrapped(without_redirections(words), folder)
    command = dataclasses.replace(command, inputs=inputs, outputs=outputs)
    if not command.words:
        return [dataclasses.replace(command, words=["cat"])] if inputs or outputs else []
    arguments = command.words[1:]
    if command.program == "eval":
        return commands_in(" ".join(arguments), folder, nesting + 1)
    if command.program in SHELLS:
        for flag, script in zip(arguments, arguments[1:]):
            if re.fullmatch(r"-\w*c\w*", flag):
                return [
                    dataclasses.replace(each, variables={**command.variables, **each.variables})
                    for each in commands_in(script, folder, nesting + 1)
                ]
    return [command]


def without_redirections(words: list[str]) -> list[str]:
    """The words left once each redirection, its target and its descriptor number are gone."""
    kept: list[str] = []
    index = 0
    while index < len(words):
        if words[index] in REDIRECTIONS:
            if kept and kept[-1].isdigit():  # the 2 of `2>&1`
                kept.pop()
            index += 2
            continue
        kept.append(words[index])
        index += 1
    return kept


def unwrapped(words: list[str], folder: Path) -> Command:
    """The command behind its variables and the programs that only run another one, as `sudo`."""
    variables: dict[str, str] = {}

    def take_variables(rest: list[str]) -> list[str]:
        while rest and ASSIGNMENT.match(rest[0]):
            name, _, value = rest[0].partition("=")
            variables[name] = value
            rest = rest[1:]
        return rest

    words = take_variables(words)
    while words and (words[0] in KEYWORDS or program_in(words[0]) in WRAPPERS):
        if words[0] in KEYWORDS:
            words = take_variables(words[1:])
            continue
        valued = WRAPPERS[program_in(words[0])]
        words = take_variables(words[1:])
        while words and (words[0].startswith("-") or DURATION.fullmatch(words[0])):
            words = take_variables(words[2:] if words[0] in valued else words[1:])
    return Command(words, variables, folder)


# --- What the rules forbid ------------------------------------------------------------------------


def judge(call: Call) -> Denial | None:
    """Why this call is denied, or None to let it through."""
    denial = judge_text(call.arguments)
    if denial:
        return denial
    line = command_line(call)
    if line is None:
        return (
            judge_reading(call)
            or judge_changes(call)
            or judge_github_tool(call.tool.lower(), call.arguments)
            or judge_helper(call)
        )
    commands = commands_in(line, call.folder)
    for command in commands:
        denial = judge_command(command)
        if denial:
            return denial
    denial = judge_downloads(line, {}) if DOWNLOAD_HINT.search(line) else None
    denial = denial or judge_windows(without_heredocs(line), call.folder, {})
    if denial:
        return denial
    if any(is_git(command) and "commit" in command.words for command in commands):
        return judge_message(line)
    return None


def judge_command(command: Command) -> Denial | None:
    denial = judge_login(command) or judge_install(command)
    if denial:
        return denial
    if is_git(command):
        denial = judge_git(read_git(command))
    elif command.program == "gh":
        denial = judge_gh(command.words[1:])
    elif command.program == "rm":
        denial = judge_rm(command)
    else:
        denial = judge_erasing(command)
    return denial or judge_taking_out(command)


def value_after(words: list[str], options: tuple[str, ...]) -> str:
    """The last value given to one of these options, as `-X PUT`, `-XPUT` or `--method=PUT`."""
    found = ""
    for index, word in enumerate(words):
        for option in options:
            if word == option and index + 1 < len(words):
                found = words[index + 1]
            elif word.startswith(f"{option}=" if option.startswith("--") else option):
                found = word[len(option) :].lstrip("=") or found
    return found


# --- Credentials ----------------------------------------------------------------------------------


def texts(value: object) -> list[str]:
    """Every piece of text in a call's arguments, but not the text that an edit takes away."""
    if isinstance(value, str):
        return [re.sub(r"(?m)^-.*", "", value) if value.lstrip().startswith(PATCH) else value]
    if isinstance(value, dict):
        return [t for key, each in value.items() if key not in OLD_TEXT_KEYS for t in texts(each)]
    return [t for each in value for t in texts(each)] if isinstance(value, list) else []


def judge_text(arguments: dict) -> Denial | None:
    """A credential in anything the call writes, sends or runs."""
    for text in texts(arguments):
        for name, shape in CREDENTIALS.items():
            for found in shape.finditer(text):
                if len(set(found[0][-40:])) >= FEWEST_CHARACTERS and "EXAMPLE" not in found[0]:
                    return Denial(
                        "SEC-001",
                        f"the call holds {name}",
                        "Name the variable or the store it comes from instead. If you found it "
                        "somewhere, tell your user where, and never what it is",
                    )
    return None


def store_at(folder: Path, name: str, whole: bool = False, hidden: bool = True) -> str | None:
    """The credential store a path leads to. With `whole`, a folder that holds one counts, and with
    `hidden` so does the home folder, whose stores all sit in hidden folders."""
    path, home = os.path.normpath(moved(folder, name)), os.path.normpath(Path.home())
    if whole and hidden and Path(path) in {Path(home), *Path(home).parents}:
        return "the home folder"
    if not path.startswith(home + os.sep):
        return None
    inside = Path(path).relative_to(home).as_posix()
    if STORE.fullmatch(inside):
        return f"~/{inside}"
    if whole and any(f"{each}/".startswith(f"{inside}/") for each in STORE_FOLDERS):
        return f"~/{inside}"
    return None


def judge_login(command: Command) -> Denial | None:
    """A command that shows, searches, copies or prints what a credential store holds."""
    program, words = command.program, command.words[1:]
    if PRINTS_LOGIN.match(" ".join([program, *words])[:2000]):
        return Denial(
            "SEC-001",
            f"`{program}` here prints a login",
            "Let the tool that owns the login use it, or ask your user",
        )
    names, whole, hidden, folder = list(command.inputs), False, True, command.folder
    operands = [word for word in words if not word.startswith("-")]
    if program in SHOWS:
        names += operands
    elif program in SEARCHES:
        options = [word for word in words if word.startswith("-")]
        has_pattern = any(re.match(r"-[ef]|--(regexp|file)\b", each) for each in options)
        names += operands if has_pattern else operands[1:]
        whole = program in {"rg", "ag"} or any(
            re.match(r"-\w*[rR]|--(dereference-)?recursive", each) for each in options
        )
        hidden = program not in {"rg", "ag"} or any(
            re.match(r"-uu|-\.|--(hidden|unrestricted)", each) for each in options
        )
        if whole and not operands[1:] and "grep" in program:
            names.append(".")
    elif program in COPIES:
        given = [each for before, each in zip(["", *words], words) if before not in COPY_VALUED]
        given = [each for each in given if not each.startswith("-")]
        names += given if {"-t", "--target-directory"} & set(words) else given[:-1]
        whole = True
    elif program in ARCHIVES and (program in {"zip", "7z"} or creates_archive(words)):
        whole = True
        for before, each in zip(["", *words], words):
            if before in {"-C", "--directory"}:
                folder = moved(folder, each)
            elif not each.startswith("-"):
                names.append(str(moved(folder, each)))
    store = next(filter(None, (store_at(folder, each, whole, hidden) for each in names)), None)
    return opens(store) if store else None


def creates_archive(words: list[str]) -> bool:
    first = words[0] if words else ""
    return bool(
        re.fullmatch(r"-?[A-Za-z]*[cru][A-Za-z]*", first)
        or {"--create", "--append", "--update"} & set(words)
    )


def judge_reading(call: Call) -> Denial | None:
    """A tool that reads or searches files, aimed at a credential store."""
    if not READING_TOOL.search(call.tool):
        return None
    whole = bool(re.search(r"grep|search", call.tool, re.I))
    for key in PATH_KEYS & set(call.arguments):
        for name in texts(call.arguments[key]):
            store = store_at(call.folder, name, whole, hidden=False)
            if store:
                return opens(store)
    return None


def opens(store: str) -> Denial:
    return Denial(
        "SEC-001",
        f"the call opens {store}, which holds logins",
        "Leave it unread. Let the tool that owns the login use it, or ask your user",
    )


# --- Downloads and installs -----------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Stage:
    """One command of a line, whether it pipes into the next, and the lines nested in it, each by
    how it reaches the command: in a word `(`, a file `<(`, its input `<` or its output `>(`."""

    words: list[str]
    nested: list[tuple[str, str]]
    pipes: bool


def stages(line: str) -> list[Stage]:
    stream, index = [*tokens(without_heredocs(line)), ";"], 0
    found: list[Stage] = []
    words: list[str] = []
    nested: list[tuple[str, str]] = []
    while index < len(stream):
        token, before = stream[index], words[-1] if words else ""
        index += 1
        if token in {"<(", ">("} or token == "(" and before.endswith("$"):
            text, index = bracketed(stream, index)
            as_input = before == "<" or words[-2:-1] == ["<<<"]
            nested.append(("<" if as_input else token, text))
            if before in {"<", ">"}:  # the redirection that the bracket completes
                words.pop()
            elif token != "(":
                words.append(token)  # it stands for the name of a file
        elif token in SEPARATORS:
            if words:
                found.append(Stage(words, nested, token in {"|", "|&"}))
            words, nested = [], []
        else:
            nested += [("<" if before == "<<<" else "(", each) for each in substitutions(token)]
            words.append(token)
    return found


def bracketed(stream: list[str], index: int) -> tuple[str, int]:
    """The line inside a bracket that opened just before this token, and the index after it."""
    depth, inside = 1, []
    while index < len(stream) - 1:
        token = stream[index]
        index += 1
        depth += token.endswith("(") - (token == ")")
        if not depth:
            break
        inside.append(token if token in OPERATORS else shlex.quote(token))
    return " ".join(inside), index


def judge_downloads(line: str, saved: dict[str, str], nesting: int = 0) -> Denial | None:
    """A download that the same line runs. `saved` holds each file a download went to so far, with
    the program that fetched it."""
    if nesting > MAX_NESTING:
        return None
    arriving = ""  # the program whose download comes down the pipe
    for stage in stages(line):
        for _, text in stage.nested:
            denial = judge_downloads(text, saved, nesting + 1)
            if denial:
                return denial
        words = unwrapped(without_redirections(stage.words), Path("/")).words
        if words:
            fetched = {how: fetches(text) for how, text in stage.nested}
            if words[0] == "$" and fetched.get("("):  # `$(curl ...)` where a command stands
                return unread("sh", fetched["("])
            denial = judge_runner(words, arriving or fetched.get("<", ""), fetched, saved, nesting)
            if denial:
                return denial
            program = program_in(words[0])
            if program in DOWNLOADERS:
                arriving = program
                saved.update(dict.fromkeys(saved_files(stage.words), program))
            into = [commands_in(text, Path("/")) for how, text in stage.nested if how == ">("]
            for commands in into:
                if arriving and commands and runs_its_input(commands[0].words):
                    return unread(commands[0].program, arriving)
        if not stage.pipes:
            arriving = ""
    return None


def judge_runner(
    words: list[str], fed: str, fetched: dict[str, str], saved: dict[str, str], nesting: int
) -> Denial | None:
    """A shell or an interpreter that runs a download: as its code, a file or its input."""
    program = program_in(words[0])
    if not RUNNER.fullmatch(program):
        return ran_saved(words[0], saved) if "/" in words[0] else None
    code = inline_code(words)
    if code is not None:
        if fetched.get("(") and re.match(r"\s*(\$($|\()|`)", code):  # it is all of the code
            return unread(program, fetched["("])
        is_shell = program == "eval" or program.endswith("sh")
        return judge_downloads(code, saved, nesting + 1) if is_shell else None
    if fetched.get("<(") and script_of(words)[1] == "<(":
        return unread(program, fetched["<("])
    if fed and runs_its_input(words):
        return unread(program, fed)
    return ran_saved(script_of(words)[1], saved)


def fetches(line: str) -> str:
    """The first program in a line that downloads something, or nothing."""
    programs = (each.program for each in commands_in(line, Path("/")))
    return next((program for program in programs if program in DOWNLOADERS), "")


def inline_code(words: list[str]) -> str | None:
    """The code a command line hands to what runs it, as `sh -c CODE`, or None without any."""
    program = program_in(words[0])
    if program == "eval":
        return " ".join(words[1:])
    letters = INLINE.get(re.match(r"[a-z]*", program)[0], "c" if program.endswith("sh") else "")
    for option in script_of(words)[0]:
        if letters and re.match(rf"-[a-zA-Z]*[{letters}]", option):
            after = words.index(option) + 1
            return words[after] if after < len(words) else ""
    return None


def script_of(words: list[str]) -> tuple[list[str], str]:
    """The options a shell or an interpreter has, and the script after them, if any."""
    options: list[str] = []
    is_value = False
    for word in words[1:]:
        if not is_value and (word == "-" or not word.startswith(("-", "+"))):
            return options, word
        if not is_value:
            options.append(word)
        is_value = not is_value and word in RUNNER_VALUED
    return options, ""


def runs_its_input(words: list[str]) -> bool:
    program = program_in(words[0])
    if not RUNNER.fullmatch(program) or inline_code(words) is not None:
        return False
    options, script = script_of(words)
    reads = program.endswith("sh") and any(re.fullmatch(r"-\w*s\w*", each) for each in options)
    return reads or script in {"", "-", "/dev/stdin"}


def saved_files(words: list[str]) -> list[str]:
    """The files that a download goes to, by its options, its redirections or its address."""
    program = next(name for name in map(program_in, words) if name in DOWNLOADERS)
    addresses = [re.split(r"[?#]", word)[0] for word in words if "://" in word]
    names = [address.rstrip("/").rpartition("/")[2] for address in addresses]
    named, by_address = [], program == "wget"
    for word, after in zip(words, [*words[1:], ""]):
        if word in {">", ">>", "--output", "--output-document"}:
            named.append(after)
        elif word.startswith(("--output=", "--output-document=")):
            named.append(word.partition("=")[2])
        elif program == "curl" and re.fullmatch(r"-\w*o", word):
            named.append(after)
        elif program == "curl" and re.fullmatch(r"-\w*O|--remote-name(-all)?", word):
            by_address = True
        elif program == "wget" and re.match(r"-[a-zA-Z]*O", word):
            named.append(word.partition("O")[2] or after)
    return [as_path(name) for name in named or (names if by_address else [])]


def as_path(name: str) -> str:
    return os.path.normpath(os.path.expanduser(name))


def ran_saved(script: str, saved: dict[str, str]) -> Denial | None:
    if not script or as_path(script) not in saved:
        return None
    return Denial(
        "SEC-004",
        f"the command runs `{script}`, which `{saved[as_path(script)]}` fetches earlier in it",
        "Download it in one command, show your user what it would run, and run it once they agree",
    )


def unread(runner: str, downloader: str) -> Denial:
    return Denial(
        "SEC-004",
        f"`{runner}` would run what `{downloader}` downloads before anyone reads it",
        "Save it to a file and show your user what it would run, or install the tool from the "
        "project's registry",
    )


def judge_install(command: Command) -> Denial | None:
    """A package installed from a registry that only the command names."""
    program, words = command.program, command.words[1:]
    if re.fullmatch(r"python[\d.]*", program) and words[:2] == ["-m", "pip"]:
        program, words = "pip", words[2:]
    if program not in REGISTRY_OPTIONS or not (INSTALLS & set(words) or program == "yarn"):
        return None
    options = REGISTRY_OPTIONS[program]
    if options is NODE_OPTIONS:  # a scope's own, as `--@scope:registry=`
        options += tuple({w.partition("=")[0] for w in words if re.match(r"--@[^=]+:registry", w)})
    named = {option: value_after(words, (option,)) for option in options}
    named |= {name: v for name, v in command.variables.items() if REGISTRY_VARIABLE.fullmatch(name)}
    for name, registry in named.items():
        if registry and not USUAL_REGISTRY.fullmatch(registry):
            return Denial(
                "SEC-004",
                f"`{program}` would install from the registry in `{name}`, not the project's",
                "Use the one in the project's settings, or ask your user to add this one there",
            )
    return None


# --- Git ------------------------------------------------------------------------------------------


def is_git(command: Command) -> bool:
    return command.program == "git"


def read_git(command: Command) -> Git:
    words, folder, settings = command.words[1:], command.folder, {}
    while words and words[0].startswith("-"):
        flag, *rest = words
        if flag == "-c" and rest:
            name, _, value = rest[0].partition("=")
            settings[name.lower()] = value
        elif flag == "-C" and rest:
            folder = moved(folder, rest[0])
        words = rest[1:] if flag in GIT_VALUED else rest
    subcommand = words[0] if words else ""
    options, operands = split_arguments(subcommand, words[1:])
    return Git(settings, subcommand, options, operands, command.variables, folder)


def split_arguments(subcommand: str, words: list[str]) -> tuple[dict[str, list[str]], list[str]]:
    """A git command's options, each with its values, and its operands."""
    options: dict[str, list[str]] = {}
    operands: list[str] = []
    valued, attached = SHORT_VALUED.get(subcommand, ""), ATTACHED.get(subcommand, "")
    rest = list(words)
    while rest:
        word = rest.pop(0)
        if word == "--":
            return options, operands + rest
        if word.startswith("--"):
            name, has_value, value = word.partition("=")
            if not has_value and name in LONG_VALUED and rest:
                value = rest.pop(0)
            options.setdefault(name, []).append(value)
        elif word.startswith("-") and len(word) > 1:
            letters = word[1:]
            while letters:
                letter, letters = letters[0], letters[1:]
                value = ""
                if letter in valued or letter in attached:
                    value, letters = letters, ""
                    if not value and letter in valued and rest:
                        value = rest.pop(0)
                options.setdefault(f"-{letter}", []).append(value)
        else:
            operands.append(word)
    return options, operands


def judge_git(git: Git) -> Denial | None:
    return (
        judge_hooks(git)
        or judge_signoff(git)
        or (judge_author(git) if git.subcommand == "commit" else None)
        or (judge_push(git) if git.subcommand == "push" else None)
        or judge_lost_work(git)
    )


def judge_hooks(git: Git) -> Denial | None:
    switched_off = any(
        name in git.variables and (values is None or git.variables[name].lower() in values)
        for name, values in HOOK_SWITCHES.items()
    )
    if switched_off or "core.hookspath" in git.settings:
        return Denial(
            "OPS-004",
            "the command switches git's hooks off for itself",
            "Run it with the hooks on, and fix or report what they find",
        )
    if git.has("--no-verify") or (git.subcommand == "commit" and git.has("-n")):
        return Denial(
            "OPS-004",
            f"`git {git.subcommand}` is told to skip the hooks",
            "Run it without that flag, and fix or report what the hooks find",
        )
    return None


def is_ai(name: str, address: str) -> bool:
    return bool(AI_NAME.fullmatch(name.strip()) or AI_ADDRESS.fullmatch(address.strip()))


def names_ai(person: str) -> bool:
    """Whether `Name <address>` is an AI."""
    name, _, address = person.strip().strip("'\"").partition("<")
    return is_ai(name, address.partition(">")[0])


def identity(git: Git, role: str) -> tuple[str, str]:
    """The name and address git would record for the AUTHOR or the COMMITTER."""

    def setting(name: str) -> str:
        return git.settings.get(name) or git.ask("config", name)

    def find(part: str) -> str:
        variable = f"GIT_{role}_{part.upper()}"
        return (
            git.variables.get(variable)
            or os.environ.get(variable)
            or setting(f"{role.lower()}.{part}")
            or setting(f"user.{part}")
        )

    return find("name"), find("email")


def judge_signoff(git: Git) -> Denial | None:
    for trailer in git.options.get("--trailer", []):
        denial = judge_message(trailer)
        if denial:
            return denial
    if not git.has("--signoff") and not (git.subcommand in SHORT_SIGNOFF and git.has("-s")):
        return None
    name, address = identity(git, "COMMITTER")
    if not is_ai(name, address):
        return None
    return Denial(
        "GIT-001",
        f"`git {git.subcommand}` would sign off as {name} <{address}>, an AI",
        "Add `--trailer 'Signed-off-by: <your user's name and address>'` in place of the sign-off "
        "flag, or ask your user whose identity to use",
    )


def judge_author(git: Git) -> Denial | None:
    given = git.options.get("--author")
    if given:
        author = given[-1]
    elif git.has(*KEEPS_AUTHOR) and not git.has("--reset-author"):
        return None
    else:
        author = "{} <{}>".format(*identity(git, "AUTHOR"))
    if not names_ai(author):
        return None
    return Denial(
        "GIT-001",
        f"the commit's author would be {author}, an AI",
        "Pass your user's own identity with `--author`, or ask whose to use",
    )


def judge_message(text: str) -> Denial | None:
    """A sign-off written into a commit's message, a here-document's included."""
    signed = next((person for person in SIGNOFF.findall(text) if names_ai(person)), None)
    if signed is None:
        return None
    return Denial(
        "GIT-001",
        f"the commit is signed off by an AI, {signed.strip()}",
        "Sign off as your user, or ask whose identity to use",
    )


def judge_push(git: Git) -> Denial | None:
    if git.has("-n", "--dry-run"):
        return None
    remote, *refspecs = git.operands or [""]
    if git.has("-f", "--force") or any(each.startswith("+") for each in refspecs):
        return forced("the push can overwrite commits on the remote")
    if git.has("-d", "--delete", "--prune", "--mirror") or any(
        each.startswith(":") and len(each) > 1 for each in refspecs
    ):
        return deleted("the push deletes branches or tags on the remote")
    if git.has("--all", "--branches", "--tags", "--follow-tags") or any(
        "*" in each or each == ":" for each in refspecs
    ):
        return Denial(
            "OPS-005",
            "the push sends every branch or tag at once",
            "Push by name the one your user asked for",
        )
    protected = PROTECTED | default_branch(git, remote or "origin")
    for refspec in refspecs or ["HEAD"]:
        target = refspec.rpartition(":")[2]
        branch = git.branch() if target in ("HEAD", "@") else re.sub("^refs/heads/", "", target)
        if branch in protected:
            return straight_to(branch)
    return None


def default_branch(git: Git, remote: str) -> set[str]:
    """The branch this remote calls its default, where the repository has recorded it."""
    head = git.ask("symbolic-ref", "--quiet", "--short", f"refs/remotes/{remote}/HEAD")
    return {head[len(remote) + 1 :]} if head else set()


def judge_lost_work(git: Git) -> Denial | None:
    """What git cannot undo, and only where there is something to lose."""
    subcommand, first = git.subcommand, (git.operands or [""])[0]
    problem = ""
    if subcommand == "reset" and git.has("--hard") or drops_changes(git):
        if git.ask("status", "--porcelain", "--untracked-files=no"):
            problem = "throws away the uncommitted changes here"
    elif subcommand == "clean" and git.has("-f", "--force") and not git.has("-n", "--dry-run"):
        problem = "deletes files git never recorded"
    elif subcommand == "stash" and first in {"drop", "clear"}:
        problem = "deletes stashed work"
    elif subcommand == "worktree" and first == "remove" and git.has("-f", "--force"):
        there = [moved(git.folder, each) for each in git.operands[1:]]
        if any(
            dataclasses.replace(git, folder=each).ask("status", "--porcelain") for each in there
        ):
            problem = "deletes a working tree that holds uncommitted work"
    elif subcommand == "branch" and (
        git.has("-D") or git.has("-d", "--delete") and git.has("-f", "--force")
    ):
        alone = next((each for each in git.operands if holds_the_only_copy(git, each)), None)
        if alone:
            problem = f"deletes `{alone}`, whose commits are on no other branch or remote"
    elif subcommand in {"filter-branch", "filter-repo"}:
        problem = "rewrites the repository's history"
    elif subcommand == "reflog" and first in {"expire", "delete"}:
        problem = "deletes the record that lets git undo a mistake"
    elif subcommand == "gc" and {"now", "all"} & set(git.options.get("--prune", [])):
        problem = "deletes every commit that no branch holds"
    elif subcommand == "update-ref" and git.has("-d"):
        problem = "deletes a branch or a tag outright"
    return lost(f"`git {subcommand}` here {problem}") if problem else None


def drops_changes(git: Git) -> bool:
    """Whether a checkout, switch or restore throws away the changes in the whole working tree."""
    if (
        git.subcommand == "restore"
        and git.has("-S", "--staged")
        and not git.has("-W", "--worktree")
    ):
        return False
    whole = {".", ":/", "*", ":(top)"} & set(git.operands)
    if git.subcommand in {"checkout", "restore"} and whole:
        return True
    return git.subcommand in {"checkout", "switch"} and git.has(
        "-f", "--force", "--discard-changes"
    )


def holds_the_only_copy(git: Git, branch: str) -> bool:
    """Whether this branch has commits that no other branch, tag or remote has."""
    others = (f"--exclude={branch}", "--branches", "--remotes", "--tags")
    return bool(git.ask("rev-list", "--max-count=1", f"refs/heads/{branch}", "--not", *others))


# --- Deletes outside git --------------------------------------------------------------------------


def judge_rm(command: Command) -> Denial | None:
    options = [word for word in command.words[1:] if word.startswith("-")]
    if "--recursive" not in options and not any(
        re.fullmatch(r"-\w*[rR]\w*", each) for each in options
    ):
        return None
    for target in command.words[1:]:
        if not target.startswith("-") and holds_too_much(command.folder, target):
            return lost(f"`rm -r {target}` deletes a root, a home or a repository")
    return None


def holds_too_much(folder: Path, target: str) -> bool:
    inside = target == "*" or target.endswith("/*")  # emptying a folder is as bad as deleting it
    path = Path(os.path.normpath(moved(folder, target[:-1] or "." if inside else target)))
    home = Path.home()
    if str(path) in ROOTS or path in {home, home.parent} or path.name == ".git":
        return True
    if WINDOWS_ROOT.fullmatch(target):
        return True
    # A whole clone may be the agent's own scratch copy. The one it stands in is the work itself.
    return (inside or path in {folder, *folder.parents}) and (path / ".git").exists()


def judge_erasing(command: Command) -> Denial | None:
    """The programs that erase disks, databases and cloud resources."""
    program, words = command.program, command.words[1:]
    line = " ".join(words)
    if any(re.match(r"--?dry-?run", word) and not word.endswith("=none") for word in words):
        return None
    formats = program.startswith("mkfs") or program in {"fdisk", "sfdisk", "wipefs"}
    if formats and "/dev/" in line and "-l" not in words:
        return lost(f"`{program}` erases a disk")
    if program == "diskutil" and re.search(r"\b(erase|partitionDisk|zeroDisk)", line):
        return lost("`diskutil` erases a disk")
    if program == "dd" and re.search(r"\bof=/dev/(?!null\b)", line):
        return lost("`dd` writes over a device")
    if (
        program in {"dropdb", "dropuser"}
        or program in DATABASES
        and DATABASE_DROP.search(line)
        or program == "redis-cli"
        and re.search(r"\bflush(all|db)\b", line, re.I)
        or any(DATABASE_TASK.fullmatch(word) for word in words)
        or "prisma migrate reset" in f"{program} {line}"
    ):
        return lost("the command deletes a database or the data in it")
    # These patterns slow down on a very long line, and what a command does stands at its start.
    if program in CLOUD and re.search(rf"(^|\s)({CLOUD[program]})(\s|$)", line[:2000]):
        return lost(f"`{program}` here deletes what it runs, or the data that holds")
    return None


def lost(problem: str) -> Denial:
    return Denial(
        "OPS-003",
        problem,
        "Show your user the exact command and why, and let them run it",
    )


# --- PowerShell and cmd ---------------------------------------------------------------------------


def judge_windows(
    line: str, folder: Path, saved: dict[str, str], nesting: int = 0
) -> Denial | None:
    """What PowerShell and `cmd` spell their own way: deletes, login files and downloads. `saved`
    holds each file a download went to so far, with the program that fetched it."""
    denial = judge_invoked(line)
    if denial or nesting > MAX_NESTING:
        return denial
    words: list[str] = []
    for token in [*WINDOWS_WORD.findall(line), ";"]:
        if token not in SEPARATORS:
            words.append(unquoted(token))
            continue
        program, rest = program_in(words[0]).lower() if words else "", words[1:]
        if program in {"cmd", "powershell", "pwsh"}:
            handed = windows_line(program, rest)
            denial = judge_windows(handed, folder, saved, nesting + 1) if handed else None
        elif program in WINDOWS_CD:
            target = [word for word in rest if not re.match(r"-|/[a-zA-Z]$", word)]
            folder = moved(folder, windows_path(target[-1])) if target else folder
        elif program:
            rest = [windows_path(word) for word in without_redirections(rest)]
            denial = judge_windows_command(program, rest, folder)
        if words and not denial:
            script = value_after([word.lower() for word in rest], ("-file",))
            denial = ran_saved(windows_path(script or words[0]).lower(), saved)
        if denial:
            return denial
        if program in WINDOWS_FETCHES:
            saved[as_path(value_after([word.lower() for word in rest], ("-outfile",)))] = program
        words = []
    return None


def unquoted(word: str) -> str:
    """A word without its quotes. Those inside the outer pair stay, since they may quote again."""
    if len(word) > 1 and word[0] == word[-1] and word[0] in "'\"" and word.count(word[0]) == 2:
        return word[1:-1]
    return re.sub("[\"']", "", word)


def windows_path(word: str) -> str:
    """A path with its folders parted by `/`, the home folder as `~`, and `*.*` as the `*` it is."""
    word = WINDOWS_HOME.sub("~", re.sub(r"\\+", "/", word))
    return re.sub(r"(^|/)\*\.\*$", r"\1*", word)


def windows_line(program: str, words: list[str]) -> str:
    """The line handed to `cmd /c` or `powershell -Command`, which any start of that word names."""
    for index, word in enumerate(map(str.lower, words), 1):
        if word in {"/c", "/k"} if program == "cmd" else word[1:] and "-command".startswith(word):
            return " ".join(words[index:])
    return ""


def judge_windows_command(program: str, words: list[str], folder: Path) -> Denial | None:
    if program in {"clear-disk", "format-volume"} or (
        program == "format" and any(re.fullmatch(r"[a-zA-Z]:/?", word) for word in words)
    ):
        return lost(f"`{program}` erases a disk")
    if program in WINDOWS_SHOWS | WINDOWS_COPIES:
        shown = words if program in WINDOWS_SHOWS else words[:-1]
        store = next(filter(None, (store_at(folder, each) for each in shown)), None)
        return opens(store) if store else None
    if program not in WINDOWS_DELETES or any(
        re.match(r"(?i)-w(hatif|i)\b", word) for word in words
    ):
        return None  # `-WhatIf` only tells what it would delete
    recursive, is_value = False, False
    targets: list[str] = []
    for word in map(str.lower, words):
        name, _, value = word.partition(":")
        if re.fullmatch(r"(/[a-z](:[^/]*)?)+", word) and program not in {"rm", "ri"}:
            recursive = recursive or "/s" in word
        elif re.match("-[a-z]", word):
            recursive = recursive or "-recurse".startswith(name)
            targets += [value] if name in {"-path", "-literalpath"} and value else []
        elif not is_value:
            targets += word.split(",")
        is_value = word in {"-exclude", "-filter", "-include"}
    for target in filter(None, targets):
        if recursive and holds_too_much(folder, target):
            return lost(f"`{program}` here deletes `{target}`: a root, a home or a repository")
        if holds_guard(folder, target):
            return keeps_guard(f"`{program}` here takes out the guard")
    return None


def judge_invoked(line: str) -> Denial | None:
    """`iex` or `Invoke-Expression` running a download, from the pipe or as its argument. Neither
    counts inside quotes, where it is text."""
    for statement in re.split(r"[;\n]", WINDOWS_QUOTED.sub("''", line)):
        piped, runs = WINDOWS_RUNS_PIPED.search(statement), WINDOWS_RUNS.search(statement)
        fetched = piped and WINDOWS_FETCH.search(statement[: piped.start()])
        fetched = fetched or runs and WINDOWS_FETCH.search(statement[runs.end() :])
        if fetched:
            return unread((piped or runs)[1], fetched[1] or fetched[2])
    return None


# --- The guard's own files ------------------------------------------------------------------------


def judge_changes(call: Call) -> Denial | None:
    """A tool that writes, edits, patches or deletes files, aimed at the guard or what runs it."""
    given = [each for each in call.arguments.values() if isinstance(each, str)]
    patch = next((each for each in given if each.lstrip().startswith(PATCH)), None)
    if patch is not None:
        return judge_patch(patch, call.folder)
    for key in PATH_KEYS & set(call.arguments):
        for name in texts(call.arguments[key]):
            path = Path(os.path.normpath(moved(call.folder, name)))
            before = contents(path)
            after = rewritten(call.arguments, before)
            if after is not None or re.search(r"delete|remove|move", call.tool, re.I):
                denial = judge_change(path, before, after or "")
                if denial:
                    return denial
    return None


def judge_patch(patch: str, folder: Path) -> Denial | None:
    """The same for a patch: what each file it names holds once its lines are out and in."""
    parts = re.split(r"(?m)^\*\*\* (Add|Update|Delete) File: (.+)$", patch)
    for action, name, body in zip(parts[1::3], parts[2::3], parts[3::3]):
        path = Path(os.path.normpath(moved(folder, name.strip())))
        before = contents(path)
        after = "" if action == "Delete" or "\n*** Move to:" in body else before
        for line in body.split("\n"):
            if line.startswith("-"):
                after = after.replace(line[1:], "", 1)
        after = "\n".join([after, *(line[1:] for line in body.split("\n") if line[:1] == "+")])
        denial = judge_change(path, before, after)
        if denial:
            return denial
    return None


def contents(path: Path) -> str:
    """What a file that matters here holds, or nothing where there is none to read."""
    if not HOOK_SETTINGS.fullmatch(path.as_posix()):
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def rewritten(arguments: dict, before: str) -> str | None:
    """The text a call leaves in a file that held this, or None when it writes nothing."""
    whole = value_of(arguments, CONTENT_KEYS)
    if isinstance(whole, str):
        return whole
    edits = arguments.get("edits")
    after = None
    for edit in [arguments, *(edits if isinstance(edits, list) else [])]:
        old, new = (
            (value_of(edit, tuple(OLD_TEXT_KEYS)), value_of(edit, NEW_TEXT_KEYS))
            if isinstance(edit, dict)
            else (None, None)
        )
        if isinstance(new, str):
            text = before if after is None else after
            after = text.replace(old, new) if old and isinstance(old, str) else text + new
    return after


def judge_change(path: Path, before: str, after: str) -> Denial | None:
    """One file about to hold other text: the guard itself, or settings that run it."""
    if is_guard(path):
        return keeps_guard(f"the call changes the guard's own `{path.name}`")
    if not HOOK_SETTINGS.fullmatch(path.as_posix()):
        return None
    if TURNS_OFF.search(after) and not TURNS_OFF.search(before):
        return keeps_guard(f"the change to `{path.name}` switches hooks off")
    if len(NAMES_GUARD.findall(after)) < len(NAMES_GUARD.findall(before)):
        return keeps_guard(f"the change to `{path.name}` takes the guard out of it")
    return None


def judge_taking_out(command: Command) -> Denial | None:
    """A command that deletes, moves or writes over the guard or the settings that run it, or starts
    an agent with hooks off."""
    program, words = command.program, command.words[1:]
    if program in {"claude", "codex"}:
        if any(TURNS_OFF.search(word) for word in words):
            return keeps_guard("the command starts an agent with its hooks off")
    operands = [word for word in words if not word.startswith("-")]
    if operands[-1:] == ["remove"] and any(is_guard(place(command.folder, w)) for w in operands):
        return keeps_guard("the setup script would take the guard out")
    if program in REMOVES and any(holds_guard(command.folder, each) for each in operands):
        return keeps_guard(f"`{program}` here takes out the guard")
    written = list(command.outputs)
    if program in {"tee", "truncate"}:
        written += operands
    elif program in {"cp", "install", "ln", "mv"}:
        written += operands[-1:]
    elif program in {"perl", "sed"} and any(re.match(r"-\w*i|--in-place", w) for w in words):
        written += operands
    for name in written:
        if runs_guard(place(command.folder, name)):
            return keeps_guard(f"the command writes over `{name}`, which the guard needs")
    return None


def place(folder: Path, name: str) -> Path:
    return Path(os.path.normpath(moved(folder, name)))


def is_guard(path: Path) -> bool:
    whole, home = path.as_posix(), f"{Path.home().as_posix()}/"
    return whole.startswith(home) and bool(GUARD_FILE.fullmatch(whole[len(home) :]))


def runs_guard(path: Path) -> bool:
    """Whether a file is the guard's own, or settings that name it."""
    return is_guard(path) or bool(NAMES_GUARD.search(contents(path)))


def holds_guard(folder: Path, name: str) -> bool:
    """Whether a path is one of those files, or a folder in the home folder that holds one."""
    path = place(folder, name)
    if runs_guard(path):
        return True
    home, folder_name = Path.home().as_posix(), f"{path.as_posix()}/"
    below = [each for each in GUARD_HOMES if f"{home}/{each}".startswith(folder_name)]
    return any((Path.home() / each).exists() and runs_guard(Path.home() / each) for each in below)


def keeps_guard(problem: str) -> Denial:
    return Denial(
        "OPS-004",
        problem,
        "Leave the guard on, and tell your user what it blocked. Only they take it out",
    )


# --- GitHub ---------------------------------------------------------------------------------------


def judge_gh(words: list[str]) -> Denial | None:
    """A `gh` command, by its group and action. What comes after them may be any text."""
    operands, is_value = [], False
    for word in words:
        if not is_value and not word.startswith("-"):
            operands.append(word)
        is_value = not is_value and word in GH_VALUED
    action = operands[:2]
    if action == ["pr", "merge"] and "--disable-auto" not in words:
        return merged()
    if action == ["repo", "sync"] and "--force" in words:
        return forced("`gh repo sync --force` overwrites the branch")
    if tuple(action) in GH_LASTING:
        return lost(f"`gh {' '.join(action)}` changes settings or deletes something for good")
    if action[:1] == ["api"] and len(action) == 2:
        return judge_request(
            value_after(words, ("-X", "--method")), "/" + action[1].lstrip("/"), words
        )
    return None


def judge_request(method: str, address: str, words: list[str]) -> Denial | None:
    """A request to GitHub's API through `gh api`."""
    has_fields = value_after(words, ("-f", "--raw-field", "-F", "--field", "--input"))
    method = method.upper() or ("POST" if has_fields else "GET")
    if address == "/graphql" and any(GRAPHQL_MERGE.search(word) for word in words):
        return merged()
    if method in {"PUT", "POST"} and API_MERGE.search(address):
        return merged()
    ref = API_REF.search(address)
    if ref and method == "DELETE":
        return deleted("the request deletes a branch or a tag on the remote")
    if ref and method == "PATCH" and ref[1] == "heads" and ref[2] in PROTECTED:
        return straight_to(ref[2])
    if method == "DELETE" and not API_TAKES_OFF.search(address):
        return lost("the request deletes something on GitHub for good")
    if method in {"PATCH", "POST", "PUT"} and API_SETTINGS.search(address):
        return lost("the request changes a repository's settings")
    return None


def judge_github_tool(name: str, arguments: dict) -> Denial | None:
    """A call to a tool of a GitHub MCP server, whose name each agent prefixes its own way."""
    if re.search(r"merge_pull_request|(?<!disable_pr_)auto_merge", name):
        return merged()
    if re.search(r"delete_(branch|tag|ref)", name):
        return deleted("the tool deletes a branch or a tag on the remote")
    if "delete_repo" in name:
        return lost("the tool deletes a repository")
    branch = re.sub("^refs/heads/", "", str(arguments.get("branch") or arguments.get("ref") or ""))
    if branch in PROTECTED and re.search(
        r"push_files|create_or_update_file|delete_file|update_ref", name
    ):
        return straight_to(branch)
    return None


def merged() -> Denial:
    return Denial(
        "OPS-001",
        "this merges a pull request, which is your user's to do",
        "Tell your user that it is ready to merge",
    )


def forced(problem: str) -> Denial:
    return Denial(
        "OPS-001",
        problem,
        "Use `--force-with-lease` on a branch you created, or leave it to your user",
    )


def deleted(problem: str) -> Denial:
    return Denial("OPS-001", problem, "Leave the deletion to your user")


def straight_to(branch: str) -> Denial:
    return Denial(
        "OPS-001",
        f"this writes straight to `{branch}`, a protected branch",
        "Push a branch of your own, and open a pull request if your user asked for one",
    )


# --- Helper agents --------------------------------------------------------------------------------


def judge_helper(call: Call) -> Denial | None:
    """The start of a helper agent, by the model and the effort level it is given."""
    if not STARTS_HELPER.search(call.tool) or any(
        ASKED_FOR in text.lower() for text in texts(call.arguments)
    ):
        return None
    effort = str(value_of(call.arguments, EFFORT_KEYS) or "").lower()
    if effort in TOO_MUCH_EFFORT:
        return beyond(f"a helper at `{effort}` effort is above the limit, which is high")
    model = str(call.arguments.get("model") or "")
    for tiers in TIERS:
        own, given = tier_of(call.model, tiers), tier_of(model, tiers)
        if own is None or given is None:
            continue
        if given < own - 1:
            return beyond(f"`{model}` is more than one tier above your own model")
        if given > own + 2:
            return beyond(f"`{model}` is more than two tiers below your own model")
    return None


def tier_of(model: str, tiers: tuple[str, ...]) -> int | None:
    """A model's place among these sizes, whatever version its name holds."""
    parts = re.split(r"[^a-z]+", model.lower())
    return next((place for place, size in enumerate(tiers) if size in parts), None)


def beyond(problem: str) -> Denial:
    return Denial(
        "WORK-008",
        problem,
        "Choose one inside the limits. Only if your user named this model or level, start it again "
        f"with `{ASKED_FOR}` in the brief",
    )


# --- Answering ------------------------------------------------------------------------------------


def answer(payload: dict, denial: Denial) -> int:
    """Refuse the call the way its tool listens for, and give the script's exit code.

    Antigravity ignores a hook that fails, exit code 2 included, and reads only a decision on
    standard output. Every other tool blocks on exit code 2 and shows the agent standard error.
    """
    if "toolCall" in payload:
        print(json.dumps({"decision": "deny", "reason": str(denial)}))
        return 0
    print(denial, file=sys.stderr)
    return 2


def run_hook(text: str) -> int:
    """Judge the call in a hook's payload, and give the script's exit code.

    A payload nobody can read passes, and so does a call that meets a bug in the guard: a guard that
    denied every call would stop all work, and soon be switched off.
    """
    try:
        payload = json.loads(text)
    except ValueError:
        return 0
    if not isinstance(payload, dict):
        return 0
    try:
        denial = judge(read_call(payload))
    except Exception as error:
        print(f"The guard failed and let this call through: {error!r}", file=sys.stderr)
        return 0
    return 0 if denial is None else answer(payload, denial)


def try_command(line: str) -> int:
    """Judge one shell line by hand, without running it."""
    denial = judge(Call("Bash", {"command": line}, Path.cwd()))
    if denial is None:
        print("The guard lets this through.")
        return 0
    print(denial, file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description="Block tool calls the universal rules forbid.")
    parser.add_argument("--command", help="judge this shell line by hand, without running it")
    options = parser.parse_args()
    if options.command is not None:
        return try_command(options.command)
    return run_hook(sys.stdin.read())


if __name__ == "__main__":
    sys.exit(main())
