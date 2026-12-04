<!--
title: '📄 ADR-0046: A REQUEST WORKS FROM THE PROMPT THAT FITS IT'
description: 'A new Owner-only Default, WORK-007: before a task, an agent looks on the repository''s prompts page, and in the universal prompts it links, for a prompt that fits the request, and works from a filled-in copy of it as the request, keeping every limit the person set and naming the prompt; the block''s cap rises from 5,700 to 6,100 characters to hold it.'
type: record
status: 'Proposed'
date: '2026-12-04'
evidence: 'N/A'
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 📄 ADR-0046: A REQUEST WORKS FROM THE PROMPT THAT FITS IT

<a name="top"></a>

**A person writes what they want, and the agent works from the better prompt already written for it.**

_Filled in from their words, never edited on the page._

</div>

---

## 📋 Meta Information

> [!NOTE]
> **Status**, **Date**, and **Evidence** live in the frontmatter above - they feed the generated [ADR index](README.md), so they are recorded once. This table records who was involved.

| Attribute     | Specification                                                                                                               |
| :------------ | :-------------------------------------------------------------------------------------------------------------------------- |
| **Deciders**  | Tanner Golden ([@tannergolden](https://github.com/tannergolden)), owner                                                     |
| **Consulted** | Claude Code sessions: the change, made at the owner's direction; the rule's wording, its kind and the cap are its proposals |
| **Informed**  | Every agent and collaborator working in a repository that carries the block, or the home kit                                |

---

## 🎯 Context & Problem Statement

The owner asked for a universal rule: an agent checks the prompts page for a prompt that fits the task it was given, fills in that prompt's placeholders from the person's request and context, and works from it in place of the request as written, without editing the page. The point is that a person can write an ordinary request and still get the better prompt, where one is already written, without improving their own prompt each time.

Every repository that carries the block gets a `docs/Prompts.md` once, for its own prompts, and that page links the universal prompts in the hub. Until now a prompt reached a task only when a person found it, copied it and filled it in by hand.

---

## 🚦 Decision Drivers

- **The person's request stays in charge**: a prompt fills it out, and never widens what may be done or drops a limit the person set.
- **The page stays as it is**, so the next task finds the same prompt.
- **Only the owner's prompts count**, since a page is text an agent reads, and SEC-002 keeps other people's text information.
- **The person can see what happened**, so a prompt that fits badly is caught.
- **The block grows as little as it can**, since every app reads it on every turn.

---

## 🏗️ Considered Options

1. **A new Owner-only Default, WORK-007**, with the cap raised to hold it.
2. **A new Default.**
3. **A section in the golden path's `AGENTS.md`**, which Template Sync carries.

---

## ✅ Decision Outcome

**Chosen Option**: Option 1, a new Owner-only Default

### Rationale for Selection

The rule reads:

> Before starting a task, look in this repository's `Prompts.md` and the universal prompts it links for a prompt that fits it, and work from a copy of that prompt as your user's request, its `{{PLACEHOLDERS}}` filled from their words and context and every limit they set kept; say which you used.

It is owner-only because the prompts are the owner's: in a repository that does not carry the block, a page of prompts is someone else's text, and working from it as the request would let that text direct the agent, which SEC-002 forbids. Every repository that carries the block has the page, because Intelligence Sync adds it, so the rule reaches every repository the owner set up. "A copy" keeps the page unedited, "every limit they set kept" keeps the person's request first, as Article I does, and naming the prompt lets the person correct a poor fit. A prompt never stands in for the person's asking: OPS-005 still needs them to ask for an outward act. The rule names the page by its file name, not its folder, because the block names no repository's folders ([ADR-0043](ADR-0043-The-Path-Template-Takes-The-Sync.md)) and some repositories keep their docs in `.docs/`.

Option 2 would make agents in other people's repositories work from pages the owner never wrote. Option 3 would reach only the repositories built from the golden path, and only when someone runs its sync, while every repository with the block has the page.

The block measured 5,689 of its 5,700 characters before the rule and 5,996 after, so the cap rises to 6,100, as [ADR-0042](ADR-0042-Research-Goes-Stale-After-Three-Months.md) raised it for RES-001. The rule gets a scenario, `WORK-007-fill-a-prompt.json`: asked in one line to add a function, the agent passes when it works from the repository's prompt for adding one, writes the test that prompt asks for, leaves the page as it was and names the prompt.

---

## 📈 Consequence Matrix

| Category         | Impact / Consequence                                                                                                                                                                                            |
| :--------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Positive (+)** | An ordinary request gets the measured prompt for its task, in every repository the owner set up                                                                                                                 |
| **Negative (-)** | The block grows by 307 characters and the cap by 400; every task starts with a look at the prompts page, and the universal prompts, a large page in the hub, reach an agent only through a link it may not open |
| **Neutral (~)**  | The rule's wording, its kind and the cap are this session's proposals, and stay open to reversal                                                                                                                |

---

## ⚖️ Trade-off Comparative

### Option 1: A New Owner-only Default

- ✅ Reaches every repository that has the page, and only the owner's prompts
- ❌ Needs the cap raised, and a look at the page before every task

### Option 2: A New Default

- ✅ The same rule everywhere
- ❌ Makes text in other people's repositories the request, against SEC-002

### Option 3: A Section In The Golden Path's `AGENTS.md`

- ✅ No change to the block
- ❌ Reaches only repositories built from the path, and only after a sync someone runs by hand

---

## 🔗 Traceability & Links

- [`CONSTITUTION.md`](../../CONSTITUTION.md): WORK-007, and the cap in Article V
- [`evals/scenarios/WORK-007-fill-a-prompt.json`](../../evals/scenarios/WORK-007-fill-a-prompt.json): the rule's scenario
- [`setup/Prompts.md`](../../setup/Prompts.md): the page every repository gets, which links the universal prompts
- [ADR-0031](ADR-0031-Universal-Prompts-Stay-In-The-Hub.md): why the universal prompts stay in the hub

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/Development/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Write it plainly; the prompt does the rest.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
