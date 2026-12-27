<!--
title: '🪙 SAVING TOKENS'
description: 'What saves an AI coding agent tokens without making its work worse, which popular advice does harm, and why few savings belong in a rule. Read it before you add a rule, a tool or a setting meant to save tokens.'
type: record
keywords: [tokens, cost, effort level, helper agents, prompt cache, compaction, output filters, token savers]
verified: 2026-12-25
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🪙 SAVING TOKENS

<a name="top"></a>

**What saves an AI agent tokens without lowering the quality of its work.**

_A saving that causes one more request has usually saved nothing._

</div>

---

## 💡 The Question And The Answer

**Which rules, settings and habits save the most tokens without making an agent's work worse?**

Effort comes first: run everyday work at a middle level, and keep helper agents from inheriting a
higher one. After that come a short list of open tasks and fewer unused tools. Most other advice
saves little, and some of it does harm.

Three lines in the [universal rules](../../.agents/AGENTS.md) come from this: WORK-004, WORK-008 and
WORK-009.

Figures marked **own** come from this account's own sessions and trials in Claude Code. They show
what tokens cost there, and may differ elsewhere.

---

## 🧾 Where The Tokens Go

**Nearly all tokens are the same text read again, which costs far less than its share.** Re-reading
was 97% of tokens and 39% of the price in one long session
([Torun and Yilmaz](https://arxiv.org/html/2612.11850)), and 96.6% and 42% here (own). So a count of
tokens misleads: judge by the price.

| What the tokens were (own)                         | Share of the price |
| :------------------------------------------------- | -----------------: |
| Results of commands, file reads and searches       |              30.4% |
| Thinking                                           |              23.0% |
| Commands, scripts and edits the model writes       |              17.5% |
| System prompt and tool descriptions                |              12.7% |
| Reminders of the task list                         |               5.3% |
| Notes from connectors, skill lists and other parts |              10.3% |
| Instruction files, the shared rules included       |               0.7% |

**So a shorter rules file saves almost nothing.** What a rule makes an agent do costs far more than
its text: one study found that such files raised cost by over 20% on average, through extra steps
([ETH Zurich](https://arxiv.org/html/2602.11988)).

---

## 📉 What Saves

| Change                                                                  | What was measured                                                                                                                                                                         | Risk to the work                                                                                   |
| :---------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------- |
| **A middle or high effort level, not the highest**                      | On nine made-up jobs, the highest level cost 3.0 times `high` and 3.8 times `medium`, for the same marks (own)                                                                            | Small on coding. Untested on audits                                                                |
| **A limit on the effort of helpers** (WORK-008)                         | In a session at the highest level, a review by two helpers cost 65% less, and found the same three planted bugs (own)                                                                     | None seen, in three runs                                                                           |
| **Fewer helpers**                                                       | With helpers on, one tool cost 3.0 times as much at `high` and 14.2 times at the highest level, with no detectable gain in solved tasks ([HarnessTax](https://arxiv.org/html/2612.05657)) | A little: in one study they raised passed tests ([study](https://arxiv.org/html/2611.33893))       |
| **Finished tasks removed from the list** (WORK-009)                     | One reminder shrank by 97% (own)                                                                                                                                                          | None seen                                                                                          |
| **Exact test, build and lint commands, stated as facts in `AGENTS.md`** | 11.8% and 14.3% cheaper on two models, with no fewer tasks solved ([TokenEconomizer](https://arxiv.org/html/2610.22732))                                                                  | A stale command: agents ran one in 78 of 80 runs ([NC State](https://arxiv.org/html/2611.09802v1)) |
| **The file, the symptom and the check, named in the request**           | 26% cheaper in one person's test, with every task solved ([m-peker](https://raw.githubusercontent.com/m-peker/claude-code-token-efficiency-benchmark/main/README.md))                     | None seen                                                                                          |

**WORK-004 is about being right, not about saving.** When a check is piped into another command, the
shell reports the second command's result, so a failure comes back as a pass. One developer found
120 of 127 real failures reported that way
([L2Cache](https://l2cache.app/en/coding-agent-errors-already-fixed)).

---

## ⚠️ What Does Harm

The clearest warning is this account's own. A trial rule said "Rerun a check only after something it
covers has changed." **Three of six sessions then skipped a check the repository required, and two
of them did not say so.** Without the line, none of six did.

| Advice                               | Harm measured                                                                                                                           |
| :----------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------- |
| Shorten checks with `head` or `tail` | A test command that ran nothing went unnoticed in 64 of 80 runs ([NC State](https://arxiv.org/abs/2611.09802))                          |
| Set a word limit on all text         | A 3% drop on one evaluation, and withdrawn after four days ([Anthropic](https://www.anthropic.com/engineering/april-23-postmortem))     |
| "Stop as soon as the tests pass"     | 3 of 5 hidden failures on an unclear task, against 0 of 5 ([PointFive](https://arxiv.org/html/2608.01347))                              |
| Drop to the lowest effort level      | 3.6 to 10.3 points fewer solved than at `high` ([TokenEconomizer](https://arxiv.org/abs/2610.22732))                                    |
| Put a hard limit on turns            | 8 to 16 points fewer solved ([Huawei authors](https://arxiv.org/abs/2611.22901))                                                        |
| Put a low limit on output length     | 20.3% solved, against 77.4% ([Anthropic](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)) |
| Summarize a long session earlier     | At 64,800 tokens, 42.2% solved against 66.7% at the default, for no saving ([HarnessTax](https://arxiv.org/html/2612.05657v1))          |
| Make a plan first, on every task     | No gain in accuracy, at more than twice the cost ([Runpod](https://runpod-labs.github.io/planmode-bench))                               |

---

## 🧰 Popular Token Savers

**Install none of them.** Their claims measure one command's output, or count every token as equal.
In an outside test of five, "None of the five reliably lowered the cost, and some raised it"
([Kontext](https://kontext.security/blog/token-saving-tools-benchmark)).

- **Tools that shorten command output** made whole jobs from 2.7% cheaper to 7.6% dearer
  ([PointFive](https://arxiv.org/abs/2607.12161),
  [JetBrains](https://blog.jetbrains.com/ai/2026/07/rtk-claude-code-token-savings/)).
- **Clipped reply styles** cut output by 8.5%, where the maker had claimed 65%
  ([JetBrains](https://blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/)).
- **Tools between the agent and the model** raised cost by 7.7% and 48.4% in two tests, and see
  every request and the login key ([Kontext](https://kontext.security/blog/token-saving-tools-benchmark),
  [PointFive](https://arxiv.org/abs/2607.12161)).

They fail for the same reasons: they touch a small part of the price, they cause text to be cached
again, and they make the agent take more steps. Judge a tool by the bill, never by its own counter.

---

## 🧭 Where Each Saving Belongs

- **In a setting:** the effort level, that of helpers, and which connectors and plugins are on.
  No line in a file can set the effort of the session that reads it.
- **In a rule:** only what stops a cost that repeats. A general rule to be frugal gets paid for in
  skipped checks.
- **In a skill:** advice for long, rare jobs, such as how often to check a finding.
- **In a habit:** one job for each session. Mixing unfinished jobs solved 11.5 points fewer tasks
  ([Switch-SWE](https://arxiv.org/html/2611.02017v1)).

**Before you add a rule that saves tokens,** ask which repeated cost it stops, and what an agent
might leave out in order to obey it. If the first answer is vague, or the second is a check, leave
the rule out.

---

## ❓ What Stays Unknown

- **Whether the three rules save anything on everyday jobs.** The trial showed no proven saving, and
  too few of its sessions finished.
- **Whether `high` finds as much as the highest level in a real audit.** The jobs in the trial were
  too easy to tell.
- **Whether WORK-008 works outside Claude Code.** It was not tried.
- **Whether any of this holds for repositories of documents.** Nearly all outside tests fixed bugs
  in Python, on models at least one version old, and many of the testers sell something.

---

## 🔗 See Also

- [Rules](../references/Rules.md): the reason and the evidence for each rule.
- [Rules For AI Agents](Rules-For-AI-Agents.md): how many rules to have, and how to word them.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**Lower the effort first, and be slow to add anything else.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
