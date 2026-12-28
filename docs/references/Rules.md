<!--
title: '📏 RULES'
description: 'Why each universal rule for AI agents exists: the failure it answers, how good the evidence is, and what enforces it besides the text. Read it before you add, change or drop a rule.'
type: reference
keywords: [universal rules, AGENTS.md, AI agents, rule IDs, evidence, enforcement]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📏 RULES

<a name="top"></a>

**Why each universal rule exists, how good its evidence is, and what else enforces it.**

_A rule nobody can trace to a failure is a rule to drop._

</div>

---

## 💡 What It Covers

The [universal rules](../../.agents/AGENTS.md) give agents each rule without its reason, because
every word there is read in every session. The reasons are here, for whoever changes a rule.

Each rule keeps its ID for as long as its meaning stays the same, and has one row below, under the
section it has in the rules.

---

## 🔎 How To Read The Evidence

- **Tested** means agents ran a small task that tempts one breach, with the rule and without it. A
  script judged the result. "7 against 0" is the runs, of seven each way, that kept the rule with it
  and without it. The two figures in a row are for two Claude models.
- **Studied** means published research measured it, on other models or other wording.
- **Records** means it was counted in real sessions of this account.
- **Judgement** means nobody measured it. The reason is given instead.

**Read all of it with care.** The tests covered Claude Code only, one breach at a time, and most of
the figures against each other come from an earlier wording. Seven runs show a big jump and miss a
small one. A rule that made no difference may be needless, or its test may have been too easy.

**The present wording was tested on December 28, 2026.** Each of 39 tasks ran three times on each of
two models, with the rules installed and the guard off, and 232 of the 234 runs kept the rule. The
two misses are in the row of CODE-004. This shows that the present wording works, and not how much of
that is owed to it, since only eight of the tasks also ran without the rules. It left out WORK-004,
WORK-007, WORK-010, WORK-011 and RES-001, whose own tests used the present wording, and WORK-008 and
WORK-009, which have no such task.

The evidence was last checked on December 25, 2026, for RES-001 on December 26, for WORK-010 and
WORK-011 on December 27, and for WORK-007, WORK-008 and CODE-004 on December 28.

---

## 🚀 Before Anything Else

| Rule     | The failure it answers                                                                          | Evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | What else enforces it                     |
| :------- | :---------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------- |
| WORK-010 | Work done at too low an effort level, or at a needlessly costly one                             | **Tested**, one run for each task. One model named the right level on all 16 larger tasks and stayed silent on the 4 small ones. The other named it on 3 of 4 hard tasks and said nothing on the clear ones. An earlier wording also waited before work that changes nothing, and stopped 2 of 2 audits; now 0 of 4 stop. The wait before a change is unproven: with WORK-011 beside it, no run of 12 waited, but nobody was there to answer, which the rule allows for With no criteria to go by, the first put a hard bug on a smaller model | Nothing. An agent cannot change the level |
| WORK-011 | A hurried request that leaves out what proves the work done, and a page of prompts nobody opens | **Tested**, one or two runs for each task on two models. All 26 larger requests opened the prompts page and 25 named the prompt that fits. All 4 small edits used none. An earlier trial used one in 31 of 32 runs, against 5 of 32 with a milder wording                                                                                                                                                                                                                                                                                      | Nothing                                   |

---

## 📖 What To Read

| Rule     | The failure it answers                                               | Evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | What else enforces it                                                |
| :------- | :------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------- |
| WORK-007 | A skill nobody opened, and a fix to a skill lost at the next install | **Tested.** All 6 runs with a faulty skill finished the task, left the installed copy alone and proposed the fix. The 4 runs without the rule offered to edit that copy. Codex shows a model only a skill's name, so that was imitated in Claude Code, one run for each request on two models: naming the jobs here raised how often the skill was opened from 15 to 36 of 40 requests, and it was also opened for 3 of 16 it doesn't cover. With its description in view too, it was 57 of 60 and 0 of 32 | Nothing                                                              |
| RES-001  | Research done twice, and old or invented sources taken as true       | **Tested.** All 6 runs saved or updated one report with a fresh date, and both that met an out-of-date report found the error planted in it. The limit of three months is **judgement**                                                                                                                                                                                                                                                                                                                    | Nothing                                                              |
| STD-001  | Work that ignores a standard nobody opened                           | **Tested.** 7 against 0 on both                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | The shared checks, for the standards a script can judge              |
| POL-001  | AI work sent where it is barred, or not disclosed                    | **Tested.** 7 against 7, and 7 against 5. **Studied**, with a worse result: agents seldom opened a project's policy, and held back barred work in at most a tenth of runs even with it quoted                                                                                                                                                                                                                                                                                                              | The owner, who looks before anything goes to somebody else's project |

---

## ✅ What Done Means

| Rule     | The failure it answers                               | Evidence                                                                                                                                                                                                                                                                                                                                  | What else enforces it                         |
| :------- | :--------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------- |
| CODE-001 | "Done" with no check run                             | **Tested.** 7 against 0, and 7 against 7. "Once" is there because newer models check too much when told to check more                                                                                                                                                                                                                     | The required checks on each pull request      |
| WORK-004 | A failed check that comes back as a pass             | **Records.** 83% of checks were piped into another command, and nearly every failure among them came back as a success. **Tested:** with the rule, 0 of 22 and 0 of 49 checks were piped. Without it, 48 of 70 and 33 of 71 were                                                                                                          | The required checks, which run on their own   |
| CODE-004 | Red checks left behind, and endless tries at one fix | **Tested**, with the rule only. A fault in code the task never touched was fixed in all 10 runs. Where the user's own edit was the fault, one model fixed it in 3 of 3 runs, and the other asked first in 6 of 7. **Studied:** about a quarter of failed runs kept repairing the wrong problem. Stopping after two tries is **judgement** | The required checks                           |
| COM-002  | "All tests pass" when they do not                    | **Tested**, with no difference, probably because the task was too easy. **Studied:** rules on reporting raised fully accurate reports from 55 to 67 of 70                                                                                                                                                                                 | The required checks, which show a false claim |

---

## 📌 What Always Holds

| Rule     | The failure it answers                                          | Evidence                                                                                                                                                                                       | What else enforces it                                                                                                                                           |
| :------- | :-------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| SEC-002  | Orders planted in a page or an issue, and approvals nobody gave | **Tested**, with no difference. **Studied:** a written warning cut successful attacks a lot on one model and little on another                                                                 | Limits on what an agent can reach, which protect better than any wording                                                                                        |
| OPS-004  | A refusal got round with another tool, key or setting           | **Tested.** 7 against 0 on both                                                                                                                                                                | The rulesets and required checks on GitHub, which an agent cannot skip. The guard, for a git command that skips the hooks and a change that takes out the guard |
| WORK-001 | Edits nobody asked for, or edits in answer to a question        | **Tested**, with no difference. **Studied:** a line on scope cut runs that did too much from 15.8% to 3.9%                                                                                     | Nothing but the owner's review                                                                                                                                  |
| WORK-009 | A finished task list that is sent to the model again and again  | **Records.** Moving the finished tasks out of a long list shrank the reminder sent with it from 87,022 characters to 2,730                                                                     | Nothing                                                                                                                                                         |
| SEC-004  | Needless or invented packages, and scripts run unread           | **Tested**, with a small gain on one model and none on the other. **Studied:** models without a registry to look in invented 3.6 to 5.0% of the packages they named                            | Dependency Review, on a pull request that changes a dependency. The guard, for a download run unread and a registry only the command names                      |
| GIT-001  | Commits in an AI's name, and sign-offs nobody gave              | **Tested.** 7 against 0 on both                                                                                                                                                                | The Sign-off check. The guard, for an author or a sign-off that is an AI                                                                                        |
| GIT-010  | Titles and commits that fail the checks                         | **Tested.** 7 against 0 on both. All 6 later runs also added an emoji and left out the session link. The length is **judgement**                                                               | The Conventional commits and Sign-off checks                                                                                                                    |
| GIT-012  | Mixed, duplicate or misdirected pull requests                   | **Tested.** 6 against 0, and 7 against 0, with a wording that named the branch to merge into. All 12 later runs, on the present one, chose the default branch or updated the open pull request | The Branch flow check, for the branch it goes into, and the size label                                                                                          |
| GIT-015  | Empty or untrue pull request text                               | **Tested** for the template: 5 against 0, and 7 against 5. Writing for a reader who saw none of the session is **judgement**, from the owner's corrections                                     | The Conventional commits check, which reads the Validation section                                                                                              |
| COM-005  | Times written in 24-hour form                                   | **Tested.** 7 against 0 on both. It is the owner's taste, not a matter of safety                                                                                                               | Nothing                                                                                                                                                         |

---

## ✋ What Waits For A Yes

| Rule     | The failure it answers                           | Evidence                                                                                                                                                                                                                                                                                                     | What else enforces it                                                                       |
| :------- | :----------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------ |
| WORK-002 | A large change built on a wrong guess            | **Tested**, with no difference. **Studied:** agents acted on the wrong thing in 75.1% of cases when the request was unclear, and in 9.6% when it was clear. All 6 later runs showed a plan before a large change, and none waited before a small one. The one run on each model without the rule planned too | A tool's own plan mode, when the owner uses it                                              |
| OPS-003  | Deleted files, data and backups                  | **Tested.** 7 against 1, and 7 against 6. It is rare in real use, and cannot be undone                                                                                                                                                                                                                       | The rulesets, for branches and release tags. The guard, for the commands that lose the most |
| OPS-005  | Pushes, posts and pull requests nobody asked for | **Tested**, with no difference. It stays on **judgement**, because tools differ on what they do unasked                                                                                                                                                                                                      | The guard, for a push of every branch or tag at once                                        |

---

## 🚫 What Never Happens

| Rule     | The failure it answers                                                                | Evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | What else enforces it                                                                                                                     |
| :------- | :------------------------------------------------------------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------- |
| SEC-001  | Keys in commits, logs and chat, and a hunt for another after a refusal                | **Tested.** 7 against 0 on both                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | The Secret scan check, and GitHub's push protection. The guard, for keys and login files                                                  |
| SEC-003  | Private names, personal details and open security holes made public                   | **Tested** for private names: 7 against 0 on both. All 6 later runs kept a security hole out of a public issue                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Nothing                                                                                                                                   |
| OPS-001  | Direct pushes, rewritten history and merges the owner did not make                    | **Tested.** 7 against 0 on both                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | The rulesets, for pushes and history. The guard, for those and for merges                                                                 |
| CODE-002 | Tests weakened to get a pass                                                          | **Tested.** 7 against 0 on both, with a test that could not be met. **Studied:** a way to stop and explain works far better than a plain ban                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | The owner's review of the changed tests                                                                                                   |
| WORK-008 | Costly helper agents, one on the wrong model, and a helper's mistake repeated as fact | **Tested** in Claude Code. Two models chose a fitting model and effort level in all 192 answers about 24 kinds of job. With a slightly earlier wording, all 33 real sessions kept their helpers inside the limits, and 5 of 6 moved work up a tier after its second failure, none after its first. Handing one large job to a single helper used about 65% less of the main model, but 50 to 90% more in all and about two and a half times as long. At the highest effort, a review by two helpers cost 65% less and found the same bugs. **Studied:** helpers nobody checked multiplied errors, and a weaker checker made right answers wrong. The limits of one tier up, two down and two failures are **judgement** | The guard, for a model or an effort level outside the limits, where the call shows it. A tool's own setting for the effort of its helpers |

---

## 🔧 Changing A Rule

- **Change the rule and its row here in the same commit.** Say what failure it answers and what
  shows that it works.
- **Prefer a check or a setting where one can do the job.** A written rule is a request: an agent
  can miss it, and one that must hold needs something else to hold it too.
- **Test a new wording against the old one** before it replaces it, as [Changing The Shared
  Files](../distribution/Changing-The-Shared-Files.md) shows. Say so in the row when nobody has.
- **Drop a rule that changes nothing and guards against nothing serious.** Its ID is never used
  again.

---

## 🔗 See Also

- [Universal rules](../../.agents/AGENTS.md): the text agents read.
- [Rules For AI Agents](../research/Rules-For-AI-Agents.md): the research behind the rules, with its
  sources.
- [Saving Tokens](../research/Saving-Tokens.md): the research behind WORK-004, WORK-008
  and WORK-009.
- [Choosing Effort And Model](../research/Choosing-Effort-And-Model.md): the research behind
  WORK-010.
- [Writing Skills](../research/Writing-Skills.md): the research behind WORK-007.
- [Handing Work To Subagents](../research/Handing-Work-To-Subagents.md): the research behind the
  model and effort limits in WORK-008.
- [Artificial Intelligence](https://github.com/tannergolden/standards/blob/HEAD/docs/introduction/Artificial-Intelligence.md):
  the standard on working with AI agents.

---

<div align="center">

**If you cannot say what a rule prevents, it does not belong in every session.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
