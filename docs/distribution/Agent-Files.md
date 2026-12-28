<!--
title: '🔎 AGENT FILES'
description: 'What the Agent Files workflow checks in a repository, the section every AGENTS.md holds, how to call the workflow, and what to do about each problem it finds. Read it when its check fails, or before you call it.'
type: reference
keywords: [shared check, AGENTS.md, universal rules section, hidden characters, skills, tool files, caller workflows]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔎 AGENT FILES

<a name="top"></a>

**Checks the files that tell AI agents how to work, in every repository that calls it.**

_An agent believes what it reads, so somebody looks first._

</div>

---

## 💡 What It Does

[`agent-files.yml`](../../.github/workflows/agent-files.yml) holds one job, **Agent files**. It
reads the files Git tracks in the repository that calls it, and runs none of them. It lives here,
and not in `.github`, because it holds each repository to the rules this one ships.

It takes no inputs, sets no outputs and needs no secret. Each problem shows on the pull request, at
its file and line where it has one, and the run's summary lists the first 50.

---

## 🤝 The Section Every AGENTS.md Holds

Copy this into the repository's `AGENTS.md`, word for word. The lines can break anywhere:

```markdown
## 🤝 Universal Rules

The owner's [universal rules](https://github.com/tannergolden/intelligence/blob/Release/.agents/AGENTS.md) bind every agent
here. If rule SEC-001 is not in your context yet, read that file's exact text, not a summary, before
you do anything else, and say so if you cannot.
```

The words are fixed because they were tried. Agents without the rules opened the link when told
this, and passed over it when told only that the rules apply, as [Delivering Rules To
Agents](../research/Delivering-Rules-To-Agents.md#-does-an-agent-open-the-link) records. This
repository's own section links to its file by path, and says the rest the same.

---

## 🧯 What It Finds

| The problem says                                                      | Because                                                                                                                 | Do this                                                                                             |
| :-------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------- |
| `is missing from the root`                                            | Each tool looks for `AGENTS.md` at the root                                                                             | Add it there                                                                                        |
| `has no section`, `has more than one` or `has to say exactly this`    | An agent without the universal rules learns of them only here                                                           | Copy [the section](#-the-section-every-agentsmd-holds), once                                        |
| `is read by one tool alone`                                           | A file such as `CLAUDE.md`, or a folder such as `.claude/`, reaches one tool, and some tools then pass over `AGENTS.md` | Move what it says to `AGENTS.md` or `.agents/`, then delete it                                      |
| `would be a copy of the universal rules`                              | Only this repository holds `.agents/AGENTS.md`, and a copy goes stale                                                   | Delete it, and keep the section with the link                                                       |
| `over the most an agent reliably reads`                               | Past 200 lines an agent follows less, and past 24,000 bytes at least one tool cuts the end off                          | Move detail to a page in `docs/`, and link it                                                       |
| `that nobody can see`                                                 | Hidden characters can hold orders that an agent reads and a reviewer doesn't                                            | Delete them. Where you didn't add them, find out who did before you trust the rest                  |
| `is not UTF-8 text` or `is a link`                                    | Nobody can review the first, and not every tool follows the second                                                      | Save the file as UTF-8, or put the file itself in the link's place                                  |
| `without a SKILL.md`, or a problem with a skill's name or description | A tool finds a skill by these, and skips one it can't read                                                              | Give the folder a `SKILL.md` that starts with its name, the same as the folder's, and a description |

It looks for hidden characters in `AGENTS.md` and everything under `.agents/`, and for one tool's
own files in the whole repository. An emoji made of several characters passes.

---

## 📞 Calling It

Give it a caller of its own, `.github/workflows/agent-files.yml`, named 🤖 Agent Files in every
repository. Copy it whole, and pin each workflow to a release's version tag:

```yaml
name: 🤖 Agent Files

# Checks the files that tell AI agents how to work, and tracks a failure on a push in an issue.

on:
  pull_request:
  push:
    branches: [Experimental, Development, Preview, Release]

permissions: {}

concurrency:
  # One group per pull request, so a later push cancels the run it supersedes. Each push run gets a
  # group of its own, so every commit that lands is checked.
  group: ${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.event.pull_request.number || github.run_id }}
  cancel-in-progress: true

jobs:
  agent-files:
    name: agent-files
    permissions:
      contents: read # check out the repository
    uses: tannergolden/intelligence/.github/workflows/agent-files.yml@<version>

  ci-failure:
    name: ci-failure
    needs: agent-files
    # Runs after the check, whatever its result.
    if: always()
    permissions:
      actions: read # read the results of this run's other jobs
      issues: write # open, comment on and close the tracking issue
    uses: tannergolden/.github/.github/workflows/ci-failure.yml@<version>
```

The `ci-failure` job is the one [`.github`](https://github.com/tannergolden/.github) shares, so its
version is `.github`'s and not this repository's. It opens an issue when a push fails, and a pull
request skips it.

The check is then named `agent-files / Agent files`. To have it block a merge, add that name to the
repository's rulesets by hand: the ⚙️ Settings run doesn't add it by itself, and keeps it once it is
there. The release you pin sets the words of the section, so a repository meets a change to them
when it moves its pin.

This repository's own caller is
[`.intelligence-agent-files.yml`](../../.github/workflows/.intelligence-agent-files.yml). It calls
the check with `$/`, which means its own copy at the same commit, so a change to the check is tried
here first.

---

## 🔗 See Also

- [Giving Agents The Rules](Giving-Agents-The-Rules.md): the other ways an agent gets them. -
  [Universal rules](../../.agents/AGENTS.md): what the section links to. - [Universal
  Workflows](https://github.com/tannergolden/standards/blob/HEAD/docs/distribution/Universal-Workflows.md):
  what every shared workflow holds to, and how a caller pins one.

---

<div align="center">

**The same few files in every repository, and nothing hidden in them.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
