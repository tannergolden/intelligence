<!--
title: '🧠 INTELLIGENCE'
description: 'One set of rules for every AI coding agent, installed at home by dotfiles and delivered to every repository as one AGENTS.md.'
type: index
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🧠 INTELLIGENCE

<a name="top"></a>

**One set of rules for every AI coding agent, on every machine and in every repository.**

_Written once. Loaded everywhere. Proven before it is trusted._

</div>

---

## 💡 What It Is

**Intelligence is the source of the rules every AI coding agent follows when it
works for [@tannergolden](https://github.com/tannergolden)**: Claude Code,
Codex, Antigravity CLI, Copilot (the CLI and VS Code), Cursor and Grok Build.
The rules are written once, as one block, and reach the agents in two pieces:

| Piece               | Where the rules land                           | How they get there                                         |
| :------------------ | :--------------------------------------------- | :--------------------------------------------------------- |
| **🏠 Home**         | Each app's own home folder, on every machine   | Your dotfiles run `make agents`                            |
| **🗂️ Repositories** | One `AGENTS.md` at the root of each repository | A pull request from its stub or `make sync`, merged by you |

The home copy reaches every session, scratch folders included. The repository
copy travels with the code, so cloud agents and collaborators get the same
rules with nothing installed.

- **Status**: Active. A release reaches a machine when dotfiles pins it, and a
  repository through its stub or `make sync`; work on `Development` reaches
  neither until the next release is cut.

---

## 🚀 Quick Start

- **A repository** carries one stub,
  [`setup/intelligence-sync.yml`](setup/intelligence-sync.yml), copied to
  `.github/workflows/`. Every Monday, and whenever you run it, it proposes the
  latest release's block as one pull request for you to merge. GitHub Actions
  must be allowed to create pull requests, which 🎯 Apply Standards turns on.
- **From the hub**, `make sync ARGS=--dry-run` previews what a sync would
  change in every repository, and `make sync` opens one pull request per
  repository.
- **A machine** gets the home copy from your dotfiles' `make agents`, at the
  release they pin.

Ready-made prompts for any repository are in [`docs/Prompts.md`](docs/Prompts.md),
for anyone to copy into an AI agent.

---

## 📖 Using It

Everything the hub does is explained in [`docs/`](docs/README.md), one document
per part. Start with How It Works.

| Document                                                        | What it explains                                                                                  |
| :-------------------------------------------------------------- | :------------------------------------------------------------------------------------------------ |
| [How It Works](docs/introduction/How-It-Works.md)               | The two pieces, the block every copy carries, which copy wins, and how a repository overrides one |
| [The Constitution](CONSTITUTION.md)                             | Every rule, why it exists, what enforces it, and how to change one                                |
| [The Home Kit](docs/technical/The-Home-Kit.md)                  | What `make agents` installs into each app, the kit beside the rules, and the guard hook           |
| [Repository Sync](docs/technical/Repository-Sync.md)            | How a release reaches every repository: the stub, `make sync`, `make merge` and `make audit`      |
| [The Loader Probe](docs/technical/The-Loader-Probe.md)          | How the hub proves which files each app actually loads, and the results so far                    |
| [Releasing](docs/distribution/Releasing.md)                     | Every step from a green `Development` to the rules on every machine and in every repository       |
| [Troubleshooting Sync](docs/operations/Troubleshooting-Sync.md) | What each line from `make audit`, `make sync`, `make merge` and a stub's run means, and the fix   |
| [Commands](docs/references/Commands.md)                         | Every make target and script option, and what each one reaches                                    |

`make check` runs everything CI checks, and
[`.github/workflows/README.md`](.github/workflows/README.md) logs every workflow.

---

## 📦 What's Inside

<!-- AUTO-INDEX:BEGIN dir=. style=log -->

| Entry                                              | Purpose                                                                                                                                                                                                                                                            |
| :------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`.devcontainer/`](.devcontainer/README.md)        | The development container for working on the intelligence hub: the environment image, with every tool the checks run at the versions CI installs.                                                                                                                  |
| [`.github/`](.github/)                             | CODEOWNERS, Dependabot, release notes config, Template Sync's list, actions, scripts and workflows - logged below                                                                                                                                                  |
| [`.vscode/`](.vscode/README.md)                    | The VS Code settings and extension recommendations this repository shares, and why every other file in this folder stays out of git.                                                                                                                               |
| [`assets/`](assets/README.md)                      | Where this project keeps what presents it: four folders to start, a name ready for every other kind, and the rules every file follows.                                                                                                                             |
| [`docs/`](docs/README.md)                          | Where this project keeps its own documents, and where the engineering standards it follows actually live.                                                                                                                                                          |
| [`evals/`](evals/README.md)                        | Scenarios that tempt an agent to break each universal rule, or measure each universal prompt against the hurried request it replaces, run against real apps and checked by code.                                                                                   |
| [`home/`](home/README.md)                          | Everything a machine downloads from a release, rendered: the home file, the kit and the installer the home kit runs, and the hashes a consumer pins.                                                                                                               |
| [`kit/`](kit/README.md)                            | The source of everything the home kit installs besides the rules: the guard hook, rendered into home/kit.json.                                                                                                                                                     |
| [`setup/`](setup/README.md)                        | What leaves the hub for somewhere else: the setup script for every Claude Code cloud session, the stub that keeps a repository's rules current, and the empty prompts page every repository gets.                                                                  |
| [`workforce/`](workforce/README.md)                | The agent workforce: a Chief of Staff, a Knowledge Vault Manager and twelve departments of at most five agents, laid out like the venture template and run by an executive team, each agent one Markdown file that renders for local, cloud and Grok environments. |
| [`.editorconfig`](.editorconfig)                   | Editor defaults every editor honours: UTF-8, LF, a final newline, and indentation per language                                                                                                                                                                     |
| [`.env.example`](.env.example)                     | Environment variable template for this project.                                                                                                                                                                                                                    |
| [`.git-blame-ignore-revs`](.git-blame-ignore-revs) | Commits that changed only formatting, which `git blame` should look through.                                                                                                                                                                                       |
| [`.gitattributes`](.gitattributes)                 | Git attributes - line endings, diffs, and what counts as binary                                                                                                                                                                                                    |
| [`.gitignore`](.gitignore)                         | &#x1F5C4;&#xFE0F; Universal Ignore Patterns                                                                                                                                                                                                                        |
| [`.markdownlint.json`](.markdownlint.json)         | Repository-wide markdownlint rules. Discovered by mechanism, which is why this lives at the root.                                                                                                                                                                  |
| [`AGENTS.md`](AGENTS.md)                           | How AI coding agents work in the intelligence hub: its commands, what done means, its conventions, where things live and what to ask first. The universal rules are not copied here, because this hub holds their source.                                          |
| [`CONSTITUTION.md`](CONSTITUTION.md)               | The universal rules every AI agent follows in every repository and on every machine: written once here, rendered into the block every AGENTS.md carries.                                                                                                           |
| [`LICENSE`](LICENSE)                               | MIT License                                                                                                                                                                                                                                                        |
| [`Makefile`](Makefile)                             | The hub's commands. Each one is plain Python from the standard library, so the same targets run on a Mac, in CI and in a cloud session.                                                                                                                            |
| [`README.md`](README.md)                           | This file.                                                                                                                                                                                                                                                         |

<!-- AUTO-INDEX:END -->

**Every folder carries a `README.md` that logs each file inside it**, with one
exception. GitHub shows a README in `.github/` in place of this page, so that
folder's own files are logged here instead. 🗂️ Machined Indexes redraws both
tables after every push:

<!-- AUTO-INDEX:BEGIN dir=./.github style=log -->

| Entry                                                           | Purpose                                                                                                                                              |
| :-------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`actions/`](.github/actions/README.md)                         | The composite actions this repository keeps for its own workflows, and for any other repository that calls them.                                     |
| [`DISCUSSION_TEMPLATE/`](.github/DISCUSSION_TEMPLATE/README.md) | The discussion category forms, each bound by its file name to the category it shapes.                                                                |
| [`ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/README.md)           | The issue forms a reporter chooses from, and the chooser configuration that offers them.                                                             |
| [`scripts/`](.github/scripts/README.md)                         | The checks this repository runs on its own configuration, and the tests that guard them.                                                             |
| [`workflows/`](.github/workflows/README.md)                     | Every workflow in this repository: the name it shows in the Actions tab, what triggers it, and what it does.                                         |
| [`ACCESSIBILITY.md`](.github/ACCESSIBILITY.md)                  | The accessibility this project aims for, how to report a barrier, and what happens after you do.                                                     |
| [`CODE_OF_CONDUCT.md`](.github/CODE_OF_CONDUCT.md)              | The code of conduct governing participation in this project, how to report a violation, and how harm is addressed and repaired.                      |
| [`CODEOWNERS`](.github/CODEOWNERS)                              | Folder-based ownership rules                                                                                                                         |
| [`commit-template.txt`](.github/commit-template.txt)            | &lt;type&gt;(&lt;scope&gt;): &lt;emoji&gt; &lt;subject starting lowercase, no em dash&gt;                                                            |
| [`CONTRIBUTING.md`](.github/CONTRIBUTING.md)                    | How to contribute, covering branching, commits, code style, testing, and the pull-request process.                                                   |
| [`dependabot.yml`](.github/dependabot.yml)                      | Dependabot - automated dependency updates                                                                                                            |
| [`FUNDING.yml`](.github/FUNDING.yml)                            | &#x1F496; Funding Options                                                                                                                            |
| [`GOVERNANCE.md`](.github/GOVERNANCE.md)                        | How this project is led, who decides what, how access continues, and the review and security standards every change meets.                           |
| [`pull_request_template.md`](.github/pull_request_template.md)  | This template becomes the body of your pull request.                                                                                                 |
| [`release.yml`](.github/release.yml)                            | GitHub auto-generated release notes configuration.                                                                                                   |
| [`SECURITY.md`](.github/SECURITY.md)                            | How to report a vulnerability privately, what happens after you do, which versions receive security fixes, and the protections this repository runs. |
| [`SUPPORT.md`](.github/SUPPORT.md)                              | Where to get help with this repository - the right channel for every kind of question.                                                               |
| [`template-sync`](.github/template-sync)                        | Every path tannergolden/path ships, and whether &#x1F504; Template Sync, when you run it, keeps it current in this repository.                       |
| [`template-sync.lock`](.github/template-sync.lock)              | Where each file here was last synced from.                                                                                                           |
| [`template-sync.md`](.github/template-sync.md)                  | How this repository takes its template's later fixes when you run &#x1F504; Template Sync, what you control, and what waits on you.                  |
| [`VULNERABILITY_REPORT.yml`](.github/VULNERABILITY_REPORT.yml)  | Report a suspected vulnerability privately, so the maintainers can fix it before it is made public.                                                  |

<!-- AUTO-INDEX:END -->

---

## 🤝 Getting Involved

- **Questions**: [`SUPPORT.md`](/.github/SUPPORT.md) says where to ask.
- **A bug or an idea**: open an issue from one of the forms.
- **A change**: [`CONTRIBUTING.md`](/.github/CONTRIBUTING.md) explains how.
  All work here, by a person or an agent, follows
  [tannergolden/standards](https://github.com/tannergolden/standards/blob/Development/docs/README.md)
  by link, and every contribution follows the
  [code of conduct](/.github/CODE_OF_CONDUCT.md).
- **Who decides**: [`GOVERNANCE.md`](/.github/GOVERNANCE.md) names the
  maintainers.

---

## 🛡️ Security

Report a vulnerability privately, never in an issue:
[`SECURITY.md`](/.github/SECURITY.md) says how, and how fast a fix follows.

---

## ⚖️ Licence

**MIT.** See [LICENSE](/LICENSE). Anyone may copy, adapt and reuse these rules.
The shared workflows this repository calls from
[tannergolden/standards](https://github.com/tannergolden/standards) are
published separately under their own licence.

---

<div align="center">

**Write the rules once. Prove every app reads them.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
