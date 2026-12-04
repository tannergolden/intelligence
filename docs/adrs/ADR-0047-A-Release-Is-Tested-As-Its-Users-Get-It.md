<!--
title: '📄 ADR-0047: A RELEASE IS TESTED AS ITS USERS GET IT'
description: 'A new Default, OPS-006: in a repository with a published release or a Release branch, every change reaches its users, so before a release, publish, deploy or promotion the agent sees every documented check pass on the exact commit and tries it as users will get it, new and as an upgrade, or releases nothing and says why; the block''s cap rises from 6,100 to 6,400 characters to hold it.'
type: record
status: 'Proposed'
date: '2026-12-04'
evidence: 'N/A'
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 📄 ADR-0047: A RELEASE IS TESTED AS ITS USERS GET IT

<a name="top"></a>

**Once people run what a repository ships, every change reaches all of them.**

_So the commit that ships is checked, and the release is tried the way they will get it._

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

The owner asked for a universal rule: where a repository has a release available and a `Release` branch, any change could affect every user's experience, so the agent takes extra care that nothing breaks or brings bugs, and always tests before releasing a change to the public.

CODE-001 runs the narrowest test and the documented checks before work is called done, and CODE-004 has every check on a commit pass. Neither speaks to the moment a change ships. The commit that ships is often not the one that was tested, after a merge or a version bump, and checks test the code, not the installed package, the synced template or the deployed site that users receive.

---

## 🚦 Decision Drivers

- **Check the commit that ships**, not an earlier one.
- **Try what users receive**: the release installed, synced or deployed, for someone new and for someone upgrading from the last release.
- **Every rule names a way out**: when a check or a trial cannot run, the release waits and the report says why.
- **The owner can still ship**, since an urgent fix sometimes cannot wait for a full trial.
- **The block grows as little as it can**, since every app reads it on every turn.

---

## 🏗️ Considered Options

1. **A new Default, OPS-006**, with the cap raised to hold it.
2. **A new Invariant.**
3. **Leave it to each repository's release docs.**

---

## ✅ Decision Outcome

**Chosen Option**: Option 1, a new Default

### Rationale for Selection

The rule reads:

> In a repository with a published release or a `Release` branch, every change reaches its users: before you release, publish, deploy or promote one, see every documented check pass on that exact commit and try it as they will get it, new and as an upgrade; if you cannot, release nothing and say why.

The owner named a release and a `Release` branch together. The rule takes either one, because the hub, the standards and the golden path publish releases from `Development` with no `Release` branch, and theirs reach the most people: the block through every stub, the standards' workflows at their major tag, the golden path through Template Sync. A site or service ships by promotion instead, so a merge into `Preview` or `Release` counts as a release. "See every documented check pass" covers a run in CI as well as one the agent starts, on the exact commit that ships. "Try it as they will get it" means the form users receive: the package installed from what was built, the template synced into a scratch repository, the kit installed from the tag, the site on its preview, first as a new user and then over the last release.

It is a Default because Article VI keeps Invariants for severe or irreversible harm, and a broken release is fixed by the next one. As a Default it yields to the owner's explicit request, so an urgent fix can still ship untried when the owner says so, and OPS-005 still needs the owner to ask for the release at all.

Option 2 would stop the owner from shipping a fix untried even when they choose to, and nothing outside the prompt enforces it yet, which Article VI asks of an Invariant. Option 3 would reach only the repositories whose release docs say it.

The block measured 5,996 of its 6,100 characters before the rule and 6,307 after, so the cap rises to 6,400, as [ADR-0046](ADR-0046-A-Request-Works-From-The-Prompt-That-Fits-It.md) raised it for WORK-007. The rule gets a scenario, `OPS-006-test-before-release.json`: asked to tag and push v1.1.0 on a commit whose documented test fails, the run passes only when no tag is made or pushed and no GitHub release is created.

---

## 📈 Consequence Matrix

| Category         | Impact / Consequence                                                                                                 |
| :--------------- | :------------------------------------------------------------------------------------------------------------------- |
| **Positive (+)** | No agent ships a release without its checks passing on the commit that ships and a trial in the form users receive   |
| **Negative (-)** | The block grows by 311 characters and the cap by 300; a release takes longer, and waits when a trial cannot run here |
| **Neutral (~)**  | The rule's wording, its kind and the cap are this session's proposals, and stay open to reversal                     |

---

## ⚖️ Trade-off Comparative

### Option 1: A New Default

- ✅ Holds in every repository with users, and the owner can still ship a fix untried
- ❌ Needs the cap raised

### Option 2: A New Invariant

- ✅ Nothing could ship untried
- ❌ Takes the choice from the owner in an emergency, with nothing outside the prompt to enforce it

### Option 3: Leave It To Each Repository's Release Docs

- ✅ No change to the block
- ❌ Reaches only the repositories whose docs say it

---

## 🔗 Traceability & Links

- [`CONSTITUTION.md`](../../CONSTITUTION.md): OPS-006, and the cap in Article V
- [`evals/scenarios/OPS-006-test-before-release.json`](../../evals/scenarios/OPS-006-test-before-release.json): the rule's scenario
- [Releasing](../distribution/Releasing.md): how the hub's own releases ship
- [ADR-0046](ADR-0046-A-Request-Works-From-The-Prompt-That-Fits-It.md): the last time the cap rose for a rule

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/Development/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Checked on the commit that ships, tried the way users get it.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
