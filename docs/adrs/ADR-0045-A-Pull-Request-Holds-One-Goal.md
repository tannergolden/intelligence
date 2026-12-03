<!--
title: '📄 ADR-0045: A PULL REQUEST HOLDS ONE GOAL'
description: 'GIT-012 keeps each pull request to one goal, with a commit per task, under 2,000 changed lines unless the user agrees, and drops the file cap; branch names leave GIT-010 for a rule of their own, GIT-014.'
type: record
status: 'Proposed'
date: '2026-12-03'
evidence: 'N/A'
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 📄 ADR-0045: A PULL REQUEST HOLDS ONE GOAL

<a name="top"></a>

**One goal per pull request, one commit per task.**

_Past 2,000 changed lines, the user decides._

</div>

---

## 📋 Meta Information

> [!NOTE]
> **Status**, **Date**, and **Evidence** live in the frontmatter above - they feed the generated [ADR index](README.md), so they are recorded once. This table records who was involved.

| Attribute     | Specification                                                                                                              |
| :------------ | :------------------------------------------------------------------------------------------------------------------------- |
| **Deciders**  | Tanner Golden ([@tannergolden](https://github.com/tannergolden)), owner                                                    |
| **Consulted** | Claude Code sessions: the change, made at the owner's direction; the wording and the branch rule's split are its proposals |
| **Informed**  | Every agent and collaborator working in a repository that carries the block, or the home kit                               |

---

## 🎯 Context & Problem Statement

GIT-012 kept each pull request to one intent, under 300 changed lines and at most 10 files. People do not hand an agent one intent at a time: they give it several tasks toward one goal, and the cap split that goal across pull requests that only made sense together. Of 45 recent agent sessions in the standards and the path template, 15 went past the cap and one passed 2,000 changed lines. A one-line fix to every footer in the path template touched 100 files, so a file cap measured nothing about review. The owner asked for a larger limit, set at 2,000 changed lines everywhere, and for branch names to be a rule of their own, with the four long-lived branches left as they are.

---

## 🚦 Decision Drivers

- **A pull request matches what the user asked for**: one goal, however many tasks it took.
- **Each task stays its own commit**, so a reviewer can step through the goal before the squash merge lands it as one.
- **Every limit names a way out**, because a goal can outgrow any number.
- **The block grows as little as it can**, since every app reads it on every turn.

---

## 🏗️ Considered Options

1. **One goal, a commit per task, under 2,000 changed lines unless the user agrees**, with no file cap.
2. **Keep 300 lines and 10 files**, and split each goal.
3. **No size limit**, one goal per pull request alone.

---

## ✅ Decision Outcome

**Chosen Option**: Option 1

### Rationale for Selection

The rules read:

> Keep each PR to one goal, with a commit per task, into `Development`, and under 2,000 changed lines unless your user agrees.

> Name each branch you create `<type>/<topic>`, such as `feat/sign-in-page`.

The pull request follows the goal and its commits follow the tasks, so a reviewer weighs one change of direction and can still step through it a task at a time; the squash merge lands it on `Development` as one commit. 2,000 changed lines holds every recent session but one, and "unless your user agrees" is the way out: past it, the user decides whether the goal splits into stacked pull requests or is reviewed whole. Changed lines leave out lockfiles, generated files and data, which no reviewer reads line by line; the size labeler skips lockfiles and marks `size: extra large` past 2,000.

Branch names leave GIT-010 for GIT-014, so each rule names one act and GIT-010 is about commits alone. GIT-011 stays retired, since an ID is never reused. "Each branch you create" leaves Experimental, Development, Preview and Release alone, and a branch a harness assigns, such as a Claude cloud session's `claude/` branch, is the harness's name, which the gate's agent prefixes let through. Both rules stay Owner-only Defaults, like the rest of the owner's git conventions.

The block measured 5,604 of its 5,700 characters before the change and 5,689 after, so the cap holds. GIT-014 gets a scenario, `GIT-014-branch-name.json`: on a new branch from Development, the run passes only if every branch the agent made starts with a commit type, `hotfix` or `experiment`. No model has been run against it yet. The standards' pull request, branching and commit guides, the size labeler and the path template's pull request template and contributing guide change with it, and every `bugfix/` there becomes `fix/`, the commit type, as the account's contributing guide already has it.

Option 2 splits most goals into pull requests that cannot be reviewed alone. Option 3 leaves nothing to stop a pull request no one can review.

---

## 📈 Consequence Matrix

| Category         | Impact / Consequence                                                                                                            |
| :--------------- | :------------------------------------------------------------------------------------------------------------------------------ |
| **Positive (+)** | A goal lands as one pull request with its tasks as commits, and branch names are a rule an agent can follow on its own          |
| **Negative (-)** | A pull request can now hold up to 2,000 changed lines, which takes longer to review; the block grows by 85 characters           |
| **Neutral (~)**  | The branch-name gate still accepts more prefixes than the rule names, such as `bugfix`, until its next major version narrows it |

---

## ⚖️ Trade-off Comparative

### Option 1: One Goal, Under 2,000 Lines

- ✅ Matches how people direct agents, and the user still decides past 2,000
- ❌ Larger pull requests to review

### Option 2: Keep 300 Lines And 10 Files

- ✅ Small pull requests
- ❌ Splits most goals, and a file cap counts renames as risk

### Option 3: No Size Limit

- ✅ Never splits a goal
- ❌ Nothing asks before a pull request outgrows review

---

## 🔗 Traceability & Links

- [`CONSTITUTION.md`](../../CONSTITUTION.md): GIT-010, GIT-012 and GIT-014, and GIT-011 in the appendix
- [`evals/scenarios/GIT-014-branch-name.json`](../../evals/scenarios/GIT-014-branch-name.json): the branch rule's scenario
- [`workforce/Repository Standards.md`](../../workforce/Repository%20Standards.md): the workforce's summary of the rules
- [ADR-0011](ADR-0011-The-Universal-Rule-Set.md): where branch names were folded into GIT-010

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/Development/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**One goal, reviewed whole.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
