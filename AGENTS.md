<!--
title: '🤖 Agent Instructions'
description: 'How AI coding agents work in the intelligence hub: its commands, what done means, its conventions, where things live and what to ask first. The universal rules are not copied here, because this hub holds their source.'
type: standard
-->

<div align="center">

# 🤖 Agent Instructions

<a name="top"></a>

**How AI coding agents, and the people beside them, work in the hub.**

_The hub's own rules here. The universal ones from their source._

</div>

---

## Start here

This hub holds the universal rules, in [`CONSTITUTION.md`](CONSTITUTION.md), and
this file holds only the hub's own: its commands, what done means, its
conventions, where things live and what to ask first. It carries no
`INTELLIGENCE` block, because a copy of the rules beside their source would be
a second source, and sync skips the hub
([ADR-0026](docs/adrs/ADR-0026-The-Hub-Keeps-Its-Own-Rules-In-AGENTS.md)).
Agents working here get the universal rules from their home copies, which
dotfiles installs on a machine and the
[cloud setup script](docs/technical/Cloud-Setup.md) writes into a Claude cloud
session.

Everything this file does not cover follows
[tannergolden/standards](https://github.com/tannergolden/standards): branches,
commit messages, sign-offs and pull requests. The code of conduct, the
contributing guide and the security policy are the account's own, which GitHub
serves to this repository from its `.github` repository.

## Commands

- `make setup`: install PyYAML, which the repository validator in `make lint` needs. CI runs it before the checks.
- `make check`: everything CI checks, which are the repository validator, `render.py --check`, `prompts.py --check`, `evals.py --check`, `workforce.py check` and every test.
- `make test`: the tests alone, every `test_*.py` in `.github/scripts/`.
- `make render`: rewrite `home/` from `CONSTITUTION.md`, the kit's sources in `kit/` and the installer.
- `make probe`: prove which instruction files each installed app loads. It makes one model call per check.
- `make evals`: measure each rule with the block and without it, and each universal prompt against the hurried request it replaces. Real runs make model calls; `ARGS=--dry-run` makes none.
- `python3 kit/guard.py --command '<command>'`: see what the guard hook would say about one command.
- `make workforce`, or `python3 .github/scripts/workforce.py check`, `render` or `install`: check the agent workforce in `workforce/`, and render or install it for one environment.
- `make audit`, `make sync` and `make merge`: reach every repository the owner owns, through the owner's `gh` login. `make merge` also starts the checks a stub's pull request waits on.

## Definition of done

- `make check` passes, and its output is in your report.
- A change to `CONSTITUTION.md`, anything in `kit/` or `.github/scripts/install.py` is followed by `make render`, and the rendered files are committed with it.
- A new rule gets a scenario in `evals/scenarios/`, and a new universal prompt a scenario in `evals/prompts/`, with a `proof` its checks pass and doing nothing fails.
- A change to the universal prompts in `docs/Prompts.md`, or to the empty page in `setup/Prompts.md`, stays as Prettier writes it, with the standards' configuration, and passes `prompts.py --check`; a reworded prompt brings its scenario in `evals/prompts/` along, and a new one gets a link in the "Find A Prompt" index.
- Every new script has tests beside it, and every folder's `README.md` logs its files.
- A change to how something works updates its document in `docs/` in the same commit, in the folder for its kind: `docs/technical/` for how a part works, `docs/distribution/` for how a release ships, `docs/operations/` for the controls and risks.

## Conventions

- Python uses the standard library only, with `from __future__ import annotations` and single quotes. Tests use `unittest`, are named `test_*.py`, and load the script they test with `importlib`.
- `install.py`, `loader-probe.py` and `kit/guard.py` run on the Python 3.9 that macOS ships, so none of them uses `match` or a runtime `X | Y`.
- A rule is one ASCII sentence, quoted under its ID in `CONSTITUTION.md`, whose Article VI sets the format. IDs are `DOMAIN-NNN` and are never reused: its appendix lists the retired ones.
- Every explanation lives in `docs/`. A folder's `README.md` says what the folder holds in a sentence or two, links the document that explains it, and logs its files.
- A document one of the templates in `docs/templates/` is for, such as an ADR or a research report, starts as a copy of that template, filed where [its README](docs/templates/README.md) says and filled in whole. Never edit a template to do a task: 🔄 Template Sync keeps them current from `tannergolden/path`.

## Where things live

| Path                                 | What                                                                                                                                                                          |
| :----------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`CONSTITUTION.md`](CONSTITUTION.md) | The source of every rule, and the order and budget of the block                                                                                                               |
| `kit/`                               | The kit's source: the guard hook every app's pre-tool hook runs                                                                                                               |
| `workforce/`                         | The agent workforce: the Chief of Staff, the Knowledge Vault Manager and the venture template's twelve departments, installed only on request                                 |
| `home/`                              | Everything a machine downloads, rendered: the home file, the kit, the installer and their hashes, which every release tag serves                                              |
| `evals/`                             | Scenarios for every rule and every universal prompt                                                                                                                           |
| `setup/`                             | The Claude cloud setup script, the stub a repository carries, and the empty prompts page every repository gets                                                                |
| `docs/Prompts.md`                    | The universal prompts, which stay in the hub: anyone copies one from here into any agent                                                                                      |
| `.github/scripts/`                   | Every script, with its test beside it: `render.py`, `kit.py`, `install.py`, `sync.py`, `prompts.py`, `evals.py`, `loader-probe.py`, `workforce.py`, and the template's checks |
| `.github/actions/`                   | The action a repository's stub runs, through `.github/workflows/sync.yml`                                                                                                     |
| `docs/introduction/`                 | Where to start: `How-It-Works.md`, which shows how the pieces fit, and the roadmap                                                                                            |
| `docs/distribution/`                 | Every step of a release, from a green `Development` to every machine and repository                                                                                           |
| `docs/technical/`                    | How every part of the hub works, one document each                                                                                                                            |
| `docs/operations/`                   | The controls and risks behind the rules, and what to do when a sync or an install goes wrong                                                                                  |
| `docs/references/`                   | Pages to look up: the glossary, the commands, the files and formats, and the eval scenario format                                                                             |
| `docs/library/`                      | Material to learn from, as the standards keep it: the prompt engineering best practices                                                                                       |
| `docs/adrs/`                         | Every decision behind the plan                                                                                                                                                |

<!-- TEMPLATE-SYNC:RESEARCH:BEGIN -->

## Research

> [!NOTE]
> **🔄 Template Sync keeps this section current** from `tannergolden/path`, here and in every
> repository built from it, and never touches the rest of this file. Write your own rules around it.

- **Every research request ends in a filed report.** When your user asks you to research, look into, compare or find out about anything, the work is done only when its report is in `docs/technical/research/`, written from `docs/templates/Research-Log.md` with every section filled in and `verified` set to the day its claims were checked, unless a section of this file that is the repository's own sends research of that kind elsewhere. Give the bottom line in your reply too.
- **One file per question**, named for its topic, such as `docs/technical/research/Message-Queues.md`. The folder's README logs every report with the date it was last verified.
- **Check the folder first.** Reuse a report on the same question verified within the last three months; reverify an older one, or redo it in the same file, before relying on it (RES-001).
- **Ask where it goes** when the research is about your user's own life and this repository is public (SEC-003).

<!-- TEMPLATE-SYNC:RESEARCH:END -->

<!-- TEMPLATE-SYNC:TEMPLATES:BEGIN -->

## Templates

- **Work from the template.** When a task produces a document one of the templates in `docs/templates/` is for, such as a technical design, an implementation plan, an ADR, a post-mortem, a runbook or a fill-in standard, write it from that template. [`docs/templates/README.md`](docs/templates/README.md) says which one fits and where its copy goes.
- **Never edit a template to do a task.** Copy it and fill in the copy. Change a template only when your user asks for a change to the template itself.
- **File each copy in the `docs/` folder it belongs in**: the destination the templates README gives it, which for a fill-in standard is its own path without `templates/`. Where none is given, use the `docs/` folder that fits its subject best, and say which in your report.
- **Fill in the whole copy**: replace every bracketed placeholder, change its `type` from `template` to its own, and delete only the sections that do not apply.

<!-- TEMPLATE-SYNC:TEMPLATES:END -->

## Gotchas

- Never edit inside `home/`. It is rendered, and `make check` fails on a hand edit.
- The guard hook denies a commit git would author as an AI. In a cloud session, pass `--author` and `--trailer 'Signed-off-by: ...'` with your user's identity, never `-s`.
- Changing `CONSTITUTION.md` changes nothing elsewhere until a release: other repositories receive the rules only through one, which their stub or `make sync` delivers.
- `sync.py`, `render.py`, `kit.py` and `prompts.py`, and `setup/Prompts.md`, also run or are read inside every repository that carries the stub, at the hub's latest release, from the archive GitHub serves. Cut Release refuses a tag without them, `.gitattributes` keeps `.github/scripts/` in that archive, and `test_stub.py` holds both.
- The universal prompts live in `docs/Prompts.md` and reach no other repository. `setup/Prompts.md` is the empty page a repository gets once; after that sync never changes a repository's page.
- Renaming or retiring a workforce seat is more than moving its file: add the old title to `workforce/setup/retired.json`, and follow "Changing A Seat" in [The Workforce](docs/technical/The-Workforce.md#changing-a-seat). `make check` then names every file that still uses it.
- Never put the `INTELLIGENCE` block in this file, and never add a `CLAUDE.md`. The hub holds the source of the rules, so a copy beside it would be a second source, and a `CLAUDE.md` would make Claude Code skip this file.

<!-- TEMPLATE-SYNC:SYNCED-FILES:BEGIN -->

## Synced files

Some files here are kept current from other repositories. [`docs/Synced-Files.md`](docs/Synced-Files.md) names
each one, the sync that owns it, and the part of it that is this repository's. Where this repository keeps its
docs in `.docs/`, read every `docs/` path in this file as `.docs/`.

- **Never bring a synced file up to date by hand**, from memory or by copying the template's: tell your user which sync to run.
- **Never edit between `INTELLIGENCE`, `TEMPLATE-SYNC` or `AUTO-INDEX` markers**, or in `.github/template-sync.lock`, and change `.github/template-sync` only when your user asks.
- **Change a synced file only for this repository's own need, when your user asks**, in the part it leaves to the repository, and say in your report how its next sync will treat the change.

<!-- TEMPLATE-SYNC:SYNCED-FILES:END -->

## Ask first

- Cutting a release, running `make sync` or `make merge` against real repositories, or running a repository's 🔁 Intelligence Sync.
- Adding any skill or subagent to the kit, which carries the guard alone ([ADR-0041](docs/adrs/ADR-0041-The-Kit-Carries-No-Skills.md)). A skill one repository needs lives in that repository.
- Changing a rule's wording, its kind or its ID.
- Adding, removing or rewording a universal prompt, which everyone copies from the hub, or changing the empty page in `setup/Prompts.md`, which every repository without one gets at the next release.

---

<div align="center">

**Rules for every repository, written here.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
