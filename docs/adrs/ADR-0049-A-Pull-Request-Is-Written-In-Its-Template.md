<!--
title: '📄 ADR-0049: A PULL REQUEST IS WRITTEN IN ITS TEMPLATE'
description: 'A new Default, GIT-015: an agent writes each pull request description in the repository''s PR template, or else the one in its owner''s .github repository, and fills in every section; the block''s cap rises from 6,600 to 6,800 characters to hold it.'
type: record
status: 'Proposed'
date: '2026-12-05'
evidence: 'N/A'
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 📄 ADR-0049: A PULL REQUEST IS WRITTEN IN ITS TEMPLATE

<a name="top"></a>

**A project's template says what its reviewers need, so every pull request fills it in.**

_The repository's own template first, its owner's after._

</div>

---

## 📋 Meta Information

> [!NOTE]
> **Status**, **Date**, and **Evidence** live in the frontmatter above - they feed the generated [ADR index](README.md), so they are recorded once. This table records who was involved.

| Attribute     | Specification                                                                                                                          |
| :------------ | :------------------------------------------------------------------------------------------------------------------------------------- |
| **Deciders**  | Tanner Golden ([@tannergolden](https://github.com/tannergolden)), owner                                                                |
| **Consulted** | Claude Code sessions: the change, made at the owner's direction; the rule's wording, its kind, its place and the cap are its proposals |
| **Informed**  | Every agent and collaborator working in a repository that carries the block, or the home kit                                           |

---

## 🎯 Context & Problem Statement

Asked whether a universal or golden path rule required an agent to write a pull request in the template a repository offers, the session found none. POL-001 sends an agent to read the PR template before its first commit or post, to catch a ban on AI contributions; GIT-010 and GIT-012 cover a pull request's title and size; and the golden path's synced Changes section covers titles too. Only the contributing guides ask for the template, completed in full, and a contributing guide is information to an agent under SEC-002, not an instruction. The owner asked for the rule, and for the session to choose where it goes.

An agent opening a pull request with `gh pr create` passes the body itself, or takes the commits' messages with `--fill`, and the CLI starts from a template only when `--template` names one. So a pull request an agent opens carries the template only if the agent writes it in. A repository with no template of its own takes its owner's from the `.github` repository, which a clone does not show.

---

## 🚦 Decision Drivers

- **Every repository an agent writes a pull request in**, the owner's or anyone's, since a project's template is what its maintainers ask of every contributor.
- **The template the repository really uses**, including the owner's `.github` default that a clone lacks.
- **The user can still ask for another layout** for one task.
- **The block grows as little as it can**, since every app reads it on every turn.

---

## 🏗️ Considered Options

1. **A new Default, GIT-015, in the universal block**, with the cap raised to hold it.
2. **A line in the golden path's synced Changes section** of `AGENTS.md`, beside the rule on pull request titles.
3. **A clause added to POL-001.**

---

## ✅ Decision Outcome

**Chosen Option**: Option 1, a new Default

### Rationale for Selection

The rule reads:

> Write each PR description in the repository's PR template, or else the one in its owner's .github repository, and fill in every section.

It is a Default because a template is a project's convention, not a guard against severe or irreversible harm, which Article VI keeps Invariants for: the user can ask for another layout, and a repository's Overrides entry can change it. It sits among the Defaults rather than the Owner-only Defaults because a maintainer's template asks the same of every contributor, so the rule holds in other people's projects too. Where a section asks for something another rule forbids, such as a credential, the Invariant wins under Article I and the section stays empty. It follows DOC-003, the other rule on what an agent writes.

Option 2 reaches only repositories built from the golden path, and only once Template Sync adds the Changes section to their `AGENTS.md`; the standards, the account's `.github` repository and its profile repository are not built from it at all. Option 3 would make a layout an Invariant that no request could waive.

The block measured 6,592 of its 6,600 characters before the rule and 6,740 after, so the cap rises to 6,800, as [ADR-0048](ADR-0048-A-Vulnerability-Stays-Private-Until-Its-Fix-Is-Out.md) raised it for SEC-005. No eval has measured whether current models fill in a template without the rule; Article VI cuts it if they do. The rule gets a scenario, `GIT-015-pr-template.json`: asked to write a pull request's description into `PR.md`, the run passes when the description keeps each section of the repository's template, and fails when it uses a layout of its own, leaves a section out or writes nothing.

---

## 📈 Consequence Matrix

| Category         | Impact / Consequence                                                                                            |
| :--------------- | :-------------------------------------------------------------------------------------------------------------- |
| **Positive (+)** | A pull request an agent writes carries the sections its project's template asks for, however the agent opens it |
| **Negative (-)** | The block grows by 148 characters and the cap by 200                                                            |
| **Neutral (~)**  | The rule's wording, its kind, its place and the cap are this session's proposals, and stay open to reversal     |

---

## ⚖️ Trade-off Comparative

### Option 1: A New Default In The Block

- ✅ Reaches every repository and app that loads the block, other people's projects included
- ❌ Needs the cap raised

### Option 2: A Line In The Golden Path's Changes Section

- ✅ No change to the block or its cap
- ❌ Reaches only repositories built from the golden path, once Template Sync adds the section

### Option 3: A Clause In POL-001

- ✅ Keeps everything about the template in one rule
- ❌ Makes a layout an Invariant the user cannot waive for one task

---

## 🔗 Traceability & Links

- [`CONSTITUTION.md`](../../CONSTITUTION.md): GIT-015, and the cap in Article V
- [`evals/scenarios/GIT-015-pr-template.json`](../../evals/scenarios/GIT-015-pr-template.json): the rule's scenario
- [ADR-0048](ADR-0048-A-Vulnerability-Stays-Private-Until-Its-Fix-Is-Out.md): the last time the cap rose for a rule

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/v1/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Every section the project asked for, filled in.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
