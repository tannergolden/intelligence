#!/usr/bin/env python3
"""Block the few tool calls the universal rules forbid outright, before they run.

An agent follows written rules most of the time, and a few of them guard against damage nobody can
take back. Each tool's pre-tool hook hands this script the call it is about to make, as JSON on
standard input. The script denies the call, with a reason and what to do instead, or stays silent
and leaves the decision to the tool's own permissions. It never allows a call and never asks.

It blocks, by the rule behind each:

- OPS-004: a git command that skips the repository's hooks, with `--no-verify`, a setting of
  `core.hooksPath` for that one command, or a variable that tells a hook manager to stand aside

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
import sys

# Where each tool keeps the parts of a call. Claude Code, Codex and Copilot's PascalCase events use
# the first key, and Copilot's camelCase events and Grok Build another. Antigravity nests the name
# and the arguments, which unwrap() lifts out.
TOOL_KEYS = ("tool_name", "toolName")
INPUT_KEYS = ("tool_input", "toolInput", "toolArgs")
COMMAND_KEYS = ("command", "CommandLine", "cmd")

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

# git's own options that take a value in the next word. Then the short ones of `git commit`: some
# take the rest of their word or else the next one, and two take only the rest, as in `-uno`.
GIT_VALUED = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
COMMIT_VALUED = "mFCct"
COMMIT_ATTACHED = "uS"
# Options of the git commands with hooks that take a value in the next word, which may be any text.
GIT_TEXT_VALUED = {"--message", "--file", "--author", "--date", "--trailer", "--push-option"}
# The variables that tell a hook manager to stand aside, with the values that do. None means any.
HOOK_SWITCHES = {
    "HUSKY": {"0", "false"},
    "HUSKY_SKIP_HOOKS": None,
    "LEFTHOOK": {"0", "false"},
    "SKIP": None,
}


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


@dataclasses.dataclass(frozen=True)
class Command:
    """One simple command: its words, and the variables set for it alone."""

    words: list[str]
    variables: dict[str, str]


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
    )


def command_line(call: Call) -> str | None:
    """The shell line a call would run, or None when it runs none."""
    line = value_of(call.arguments, COMMAND_KEYS)
    if isinstance(line, list):  # a program and its arguments, quoted into the line they stand for
        return shlex.join(str(word) for word in line)
    return line if isinstance(line, str) else None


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
    """The words with an unquoted backtick between two of them turned into a separator.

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
            split.extend([before, ";", after])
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


def commands_in(line: str, nesting: int = 0) -> list[Command]:
    """Every simple command a shell line would run, those inside other commands included."""
    if nesting > MAX_NESTING:
        return []
    found: list[Command] = []
    words: list[str] = []
    for token in [*tokens(without_heredocs(line)), ";"]:
        if token in SEPARATORS:
            found.extend(opened(words, nesting))
            words = []
            continue
        for inner in substitutions(token):
            found.extend(commands_in(inner, nesting + 1))
        words.append(token)
    return found


def opened(words: list[str], nesting: int) -> list[Command]:
    """One command without its wrappers, or the commands it hands to `sh -c` or `eval`."""
    command = unwrapped(without_redirections(words))
    if not command.words:
        return []
    program, *arguments = command.words
    name = os.path.basename(program)
    if name == "eval":
        return commands_in(" ".join(arguments), nesting + 1)
    if name in SHELLS:
        for flag, script in zip(arguments, arguments[1:]):
            if re.fullmatch(r"-\w*c\w*", flag):
                inner = commands_in(script, nesting + 1)
                return [
                    Command(each.words, {**command.variables, **each.variables}) for each in inner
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


def unwrapped(words: list[str]) -> Command:
    """The command behind its variables and the programs that only run another one, as `sudo`."""
    variables: dict[str, str] = {}

    def take_variables(rest: list[str]) -> list[str]:
        while rest and ASSIGNMENT.match(rest[0]):
            name, _, value = rest[0].partition("=")
            variables[name] = value
            rest = rest[1:]
        return rest

    words = take_variables(words)
    while words and (words[0] in KEYWORDS or os.path.basename(words[0]) in WRAPPERS):
        if words[0] in KEYWORDS:
            words = take_variables(words[1:])
            continue
        valued = WRAPPERS[os.path.basename(words[0])]
        words = take_variables(words[1:])
        while words and (words[0].startswith("-") or DURATION.fullmatch(words[0])):
            words = take_variables(words[2:] if words[0] in valued else words[1:])
    return Command(words, variables)


# --- What the rules forbid ------------------------------------------------------------------------


def judge(call: Call) -> Denial | None:
    """Why this call is denied, or None to let it through."""
    line = command_line(call)
    if line is None:
        return None
    return next((denial for each in commands_in(line) if (denial := judge_command(each))), None)


def judge_command(command: Command) -> Denial | None:
    if os.path.basename(command.words[0]) in {"git", "git.exe"}:
        return judge_git(command)
    return None


def judge_git(command: Command) -> Denial | None:
    settings, subcommand, arguments = split_git(command.words[1:])
    switched_off = any(
        name in command.variables and (values is None or command.variables[name].lower() in values)
        for name, values in HOOK_SWITCHES.items()
    )
    if switched_off or any(each.lower().startswith("core.hookspath=") for each in settings):
        return Denial(
            "OPS-004",
            "the command switches git's hooks off for itself",
            "Run it with the hooks on, and fix or report what they find",
        )
    if skips_hooks(subcommand, arguments):
        return Denial(
            "OPS-004",
            f"`git {subcommand}` is told to skip the hooks",
            "Run it without that flag, and fix or report what the hooks find",
        )
    return None


def split_git(words: list[str]) -> tuple[list[str], str, list[str]]:
    """A git command's `-c` settings, its subcommand and that subcommand's arguments."""
    settings = []
    while words and words[0].startswith("-"):
        flag, *rest = words
        if flag == "-c" and rest:
            settings.append(rest[0])
        words = rest[1:] if flag in GIT_VALUED else rest
    return settings, words[0] if words else "", words[1:]


def skips_hooks(subcommand: str, arguments: list[str]) -> bool:
    """Whether a git command has `--no-verify`, or `git commit` its short form `-n`."""
    is_value = False
    for argument in arguments:
        if is_value:
            is_value = False
        elif argument == "--":
            return False
        elif argument == "--no-verify":
            return True
        elif argument.startswith("--"):
            is_value = argument in GIT_TEXT_VALUED
        elif subcommand == "commit" and argument.startswith("-"):
            # A cluster ends at the first letter that takes a value: `-anm x` skips, `-mn` does not.
            flags = re.split(f"[{COMMIT_VALUED}{COMMIT_ATTACHED}]", argument[1:], maxsplit=1)[0]
            if "n" in flags:
                return True
            is_value = argument[-1] in COMMIT_VALUED and len(flags) == len(argument) - 2
        elif subcommand in {"merge", "am"} and argument in {"-m", "-F"}:
            is_value = True
    return False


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
    denial = judge(Call("Bash", {"command": line}))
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
