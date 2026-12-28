<!--
title: '🧠 INTELLIGENCE'
description: 'The home of what every AI agent on this account shares: the universal rules, the prompts and how each agent receives them. Read it to see what belongs here, and where the delivery is going.'
type: index
keywords: [AI agents, universal rules, universal prompts, AGENTS.md, skills, delivery]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧠 INTELLIGENCE

<a name="top"></a>

**One set of instructions for every AI agent, in every repository.**

_Written once, followed everywhere._

</div>

---

## 💡 What It Is

This repository is the one home for what every AI agent on this account shares, such as the rules
each one follows and the prompts that work anywhere. All of it lives in `.agents/`, the way
`.github` keeps GitHub's defaults in one place. What is about this repository alone stays outside.

Other repositories hold no copy. Each one's `AGENTS.md` keeps its own facts and links here.

- **[Universal rules](.agents/AGENTS.md)** bind each agent in every repository. A repository's
  own rules win over them, except where the page says that nothing does.
- **[Universal prompts](.agents/PROMPTS.md)** work in any repository as they are: copy one, paste
  it and send it. Only the one for naming a prompt has anything to fill in.
- **[Follow The Standards](.agents/skills/follow-the-standards/SKILL.md)** is a skill with the steps
  for common jobs, such as opening a pull request, reviewing a change or releasing a version.
- **[Intelligence Guard](.agents/hooks/intelligence-guard.py)** blocks a tool call that a rule
  forbids before it runs, such as a forced push, a deleted home folder or a key written into a file.
- **[Setup](.agents/setup/setup.sh)** is one script that installs all of it for Claude Code, Codex,
  Copilot, Antigravity and Grok Build, from the latest release the owner signed. A Mac runs it again
  every day. It waits for `v1.0.0`.
- **[Agent Files](docs/distribution/Agent-Files.md)** is a check other repositories call. It fails
  when an `AGENTS.md` loses its link here, or a file holds something an agent reads and a person
  can't see.
- **[Giving Agents The Rules](docs/distribution/Giving-Agents-The-Rules.md)** says how to run the
  script on a computer or in a cloud environment, and holds the prompt to paste into any other
  agent.

> [!NOTE]
> The first version is being built on `Experimental`. A part is listed on this page once it is here.

---

## 🔭 Where This Is Going

`AGENTS.md` works because AI providers settled on it: an agent reads it with no setup. No such
standard exists yet for shared rules, prompts and skills, so each agent needs its own way to
receive them.

**Once AI providers settle on a standard for this, this repository will switch to it.** The aim is
delivery that is as seamless and automatic as possible: publish a release, and every agent has it.
That is why everything shared here is a plain file. Only the parts that deliver those files would
change.

---

## 📚 Documentation

The [documentation](docs/README.md) says how each part of this repository works, and links to the
standard behind it.

---

## 💬 Getting Help

- **Ask a question or suggest a change** in this repository's
  [Discussions](https://github.com/tannergolden/intelligence/discussions), as the
  [support guide](https://github.com/tannergolden/.github/blob/HEAD/.github/SUPPORT.md) says.
- **Report a vulnerability privately**, as the
  [security policy](https://github.com/tannergolden/.github/blob/HEAD/.github/SECURITY.md) says,
  never in an issue or a discussion.
- **[@tannergolden](https://github.com/tannergolden) maintains it.**

---

## 🔖 Releases

Nothing is released yet. This repository will follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) (SemVer), and
[Changing The Shared Files](docs/distribution/Changing-The-Shared-Files.md) says which change takes
which version.

Before each MINOR or MAJOR release after `v1.0.0`, its candidate runs on the owner's own computer and
cloud environment for at least 7 full days from its publication. A PATCH doesn't wait.

---

## ✅ Checks

Run these from the root of a clone before you push, as
[Integration](.github/workflows/integration.yml) does on each pull request:

```bash
python3 -m unittest discover --start-directory tests
ruff check .
ruff format --check .
```

They need Python 3.11 or later, and Ruff at the version the `lint` job pins. The callers in
`.github/workflows/` run the account's shared checks beside them.

---

## 📜 License

No license is granted: all rights reserved. Under GitHub's Terms of Service, other GitHub users can
still view and fork this public repository, as GitHub's page _Licensing a repository_ explains.

---

## 🔗 See Also

- [Repository Defaults](https://github.com/tannergolden/.github): the community files and shared
  workflows behind every repository.
- [Repository Template](https://github.com/tannergolden/template): the files this repository started
  from.

---

<div align="center">

**Change it here, and every agent follows.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). All rights reserved.

</div>
