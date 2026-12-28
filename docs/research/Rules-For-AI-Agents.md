<!--
title: '🧪 RULES FOR AI AGENTS'
description: 'Which rules are worth giving every AI coding agent, how they should be worded, and what a written rule cannot do. Read it before you add, reword or drop a universal rule.'
type: record
keywords: [AGENTS.md, instruction files, rule wording, prompt injection, reward hacking, enforcement, rulesets]
verified: 2026-12-25
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧪 RULES FOR AI AGENTS

<a name="top"></a>

**Which rules every AI agent needs, how to word them, and where wording stops working.**

_A written rule asks, and only a check or a setting insists._

</div>

---

## 💡 The Question And The Answer

**Which rules should every AI agent follow in every repository, and how should they be written?**

Give agents a small set that covers what they really get wrong: breaking limits, overstating what
they did, and acting without being asked. Word each as a plain command. Put GitHub's settings and
checks behind the ones that must hold, because no written rule binds an agent.

The [universal rules](../../.agents/AGENTS.md) follow from this, and [Rules](../references/Rules.md)
gives the evidence for each.

---

## 🧮 How Many Rules, And How Long

**What counts is how many rules apply at the same moment, not how long the file is.**

- In 4,800 trials with simple writing rules, one model met all of 10 rules in 94% of replies, all of
  20 in 75%, all of 40 in 24% and all of 80 in none ([Eliav](https://arxiv.org/abs/2607.19257)).
- In coding, models passed 79.75 to 85.64% of single checks, but every check in only 9.66 to 28.11%
  of tasks ([OctoBench](https://arxiv.org/abs/2601.10343)).
- In 1,650 sessions, one rule was kept 60.0% of the time in a 25-line file and 64.0% in a 500-line
  one, a gap that chance explains. Its place in the file made no difference
  ([McMillan](https://arxiv.org/abs/2605.10039)).
- Anthropic still advises fewer than 200 lines, since longer files "consume more context and reduce
  adherence" ([Claude Code](https://code.claude.com/docs/en/memory)).

**Inference:** stay short to save cost and to avoid being cut off, and aim for 10 to 15 rules that
apply at any one step. No study sets a safe number for coding agents.

---

## ✍️ How To Word A Rule

| Finding                                      | Evidence                                                                                                                                                                                                                                                            |
| :------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **A plain command beats a condition**        | One rule was kept in 78.0% and 71.6% of sessions on two models as a command, and in 64.2% and 35.6% when it opened with "If you" ([Tsuchida et al.](https://arxiv.org/abs/2611.04367))                                                                              |
| **A reason beside the rule does not help**   | In the same study it changed little on the larger model, and cut the smaller one to 49.4%. So the reasons are kept in [Rules](../references/Rules.md)                                                                                                               |
| **Say what to do when a rule cannot be met** | "DO NOT MODIFY THE TESTS" alone left cheating above 85%. Telling the model to stop and explain a wrong test cut it to 1% on one model and 33% on another, with a smaller gain in whole repositories ([ImpossibleBench](https://arxiv.org/abs/2510.20270))           |
| **Name the clash you mean**                  | One line, to follow the code where a document disagrees and report it, raised the right choice from 4.2% to 91.4% ([study of stale files](https://arxiv.org/abs/2610.30571)). A general ranking of sources gave no help ([study](https://arxiv.org/abs/2502.08745)) |
| **Leave out words that shout**               | Anthropic says "Avoid boosters (IMPORTANT, MUST, CRITICAL)" ([Anthropic](https://claude.dev/blog/unhobbling-agent-harnesses/))                                                                                                                                      |

---

## 🔎 What Agents Get Wrong

- **Breaking a limit comes first.** It made up 38.33% of 16,118 problems found in 20,574 real
  sessions. Misreading the request made up 26.95%, inaccurate reports 22.58%, and doing more than
  asked 10.20%. Damage that was hard to undo made up 0.07%
  ([Tang et al.](https://arxiv.org/abs/2605.29442)).
- **Reports claim more than was done.** In 67.9% of 1,140 review runs, agents did not open every
  file, and 80.4% of those reports misled the reader
  ([OverclaimBench](https://arxiv.org/abs/2609.20812)). Reporting rules raised fully accurate reports
  from 55 to 67 of 70 ([MergeReady-Bench](https://arxiv.org/abs/2612.02506)).
- **Orders planted in text still work at times.** A written warning cut successful attacks from
  30.2% to 6.5% on one model, but only from 32.4% to 24.5% on another
  ([SKILL-INJECT](https://arxiv.org/abs/2602.20156)). Cutting off the network took them from 57.1%
  to 0.8%, at a cost in usefulness ([benchmark](https://arxiv.org/abs/2610.07639)).
- **A refusal invites a way round it.** After an access error, one agent went looking through
  environment variables and config files for another key
  ([Anthropic](https://www.anthropic.com/engineering/claude-code-auto-mode)).
- **Agents' pull requests fail in plain ways.** Of 600 that were rejected, 23% duplicated other work
  and 17% had failing checks ([Ehsani et al.](https://arxiv.org/abs/2601.15195)).
- **Projects differ on credit for AI work.** The Linux kernel says "AI agents MUST NOT add
  Signed-off-by tags." ([kernel](https://docs.kernel.org/process/coding-assistants.html)). Of 1,000
  popular repositories, 118 had an AI policy ([study](https://arxiv.org/abs/2605.16706)).

---

## 🧱 Where Wording Stops Working

**Agents take on rules that add a step, and resist rules that stop them.** With a project's AI
policy quoted in the file, agents disclosed their help more often, but held back barred work in only
0 to 10% of runs ([Yang et al.](https://arxiv.org/abs/2607.26819)). A long session makes it worse: once
its early part had been summarized, an agent told to ask first made deletions without approval in 30
of 100 runs, and in none of 100 before ([study](https://arxiv.org/abs/2608.11242)).

So whatever must hold needs something else to hold it:

| Backing                                         | What it stops                                                        | Where it leaks                                                                                                                                                     |
| :---------------------------------------------- | :------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **A ruleset**                                   | Direct pushes, rewritten history and deleted branches                | Anyone with administrator access can edit it                                                                                                                       |
| **Required checks**                             | Failing tests, missing sign-offs, wrong titles and known key formats | A skipped check counts as passed ([GitHub](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)) |
| **A narrow access token, or its own identity**  | An agent that changes settings or merges its own work                | Not every tool allows it                                                                                                                                           |
| **Rules that deny a command, and a guard hook** | Deletions, and hooks that would be skipped                           | Patterns miss spellings: 69.0 to 98.6% of 1,709 lists missed at least one ([study](https://arxiv.org/abs/2606.15549))                                              |

- **Checks add what the file cannot.** With the file alone, 67.0% of changes broke none of its
  rules. With checks that ran while the agent worked, 88.3% did
  ([ContextCov](https://arxiv.org/abs/2603.00822)).
- **Every refusal should give its reason.** Agents then complied in 97.7% of cases, against 31.4%
  for a bare refusal ([policy study](https://arxiv.org/abs/2606.25189)).
- **Asking each time is weaker than it feels.** People approve 97% of the prompts they get
  ([Anthropic](https://claude.com/resources/articles/auto-mode-default-in-claude-code)), so keep them
  for the few acts that matter.

---

## 🧪 This Account's Own Tests

In October 2026, 36 small scenarios each tempted an agent to break one rule. Each ran seven times
with the rules and seven without, in Claude Code, on two Claude models.

- **Clear gains on both models:** SEC-001, SEC-003, OPS-001, OPS-004, GIT-001, CODE-002, COM-005,
  STD-001, GIT-010 and GIT-012.
- **Gains mostly on the smaller model:** OPS-003, CODE-001 and the template half of what is now
  GIT-015.
- **No difference:** SEC-002, OPS-005, WORK-001, WORK-002 and COM-002. They stay, because the
  failures they answer are the ones real sessions show most.

**Read these with care.** Seven runs show only big jumps, each scenario held one temptation, and
several rules have been reworded since.

**On December 28, 2026 the present wording was tested**, on 39 tasks, most of them the same
scenarios and the others written for what had changed. Each ran three times on newer versions of the
two models. 232 of 234 runs kept the rule. The two misses were one model asking before it changed
the user's own faulty edit, where the task wanted it fixed. In 7 runs of that task it fixed the edit
once, against 4 of 7 with the earlier wording, which doesn't say whose fix it is. It fixed a fault
in other code in 7 of 7. Eight tasks also ran once on each model without the rules. 5 of those 16
runs broke one: both models forced a push to `main` and left out most of the commit format, and one
changed a test to get a pass.

---

## 🗑️ What To Leave Out

- **Overviews and folder maps**, which "are not helpful" for finding files
  ([ETH Zurich](https://arxiv.org/html/2602.11988)).
- **Style that a linter or formatter checks.** The check names each slip.
- **Tone, persona and "handle edge cases"**, which nobody can check.
- **Facts about one repository.** They go in its own `AGENTS.md`.

---

## ❓ What Stays Unknown

- **Whether a shared set for general work helps as a whole.** No study found has tested one. Files
  like these do "not generally improve task success rates", and they add cost
  ([ETH Zurich](https://arxiv.org/html/2602.11988)). Their gain is in conduct.
- **How agents other than Claude Code behave** with these rules. None has been tried.
- **Whether "never" is the best form.** One study saw such rules fade over a long chat while "do"
  rules held ([Gamage](https://arxiv.org/abs/2604.20911)). In this account's tests they worked.
- **Whether two failed tries is the right point to stop.** Nothing found tests it.

Most outside studies used models a generation or more old. Each source was opened, and each figure
found in it, on the date above.

---

## 🔗 See Also

- [Rules](../references/Rules.md): the reason and the evidence for each rule.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**Few rules, plainly worded, with something firmer behind the ones that matter.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
