<!--
title: '💬 PROMPTS FOR ANY REPOSITORY'
description: 'Which ready-made prompts are worth keeping for work in any repository, what a good one holds, and how an agent comes to use the right one. Read it before you add, change or drop a universal prompt.'
type: record
keywords: [prompts, PROMPTS.md, prompt library, prompt wording, matching, placeholders]
verified: 2026-12-26
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 💬 PROMPTS FOR ANY REPOSITORY

<a name="top"></a>

**Which ready-made prompts work in any repository, and how an agent finds the right one.**

_A prompt supplies what a hurried request leaves out._

</div>

---

## 💡 The Question And The Answer

**Which prompts are worth keeping for every repository, and what makes one work?**

Keep a short list, where each prompt does one job that comes up in every kind of repository. State
the result wanted, the limits, when to stop, and what proves it is done. A person's own words fill
it and always win over it, because no ready-made text can say what should happen.

For an agent to use the list at all, a firm rule has to tell it to look there first.

---

## 🏆 Which Jobs Earn A Prompt

- **Fixing and changing come first.** In about 400,000 sessions, 26% were mainly fixing, 25% writing
  code, 17% operating software and 14% planning or exploring
  ([Anthropic](https://www.anthropic.com/research/claude-code-expertise)).
- **Understanding is the commonest single request**, at 18.2% of 229,000 prompts from public
  repositories ([SWE-chat](https://arxiv.org/abs/2604.20779)).
- **Reviews and audits need the most help.** Agents skipped files in 67.9% of review runs
  ([OverclaimBench](https://arxiv.org/abs/2609.20812)), and 37.24% of sampled reports held a false
  or unsupported claim ([study](https://arxiv.org/abs/2611.25760)).
- **Handing work over pays.** A note cut the next agent's steps by 20 to 59%
  ([Handoff Debt](https://arxiv.org/abs/2606.02875)).
- **Fewer similar entries help.** Across 15 models, picking the right skill got less accurate as the
  collection grew, and similar entries were the first cause
  ([study](https://arxiv.org/abs/2605.16508)).

No study ranks these jobs, so the order on a page is **judgement**.

| Leave out                                                       | Where it belongs                           |
| :-------------------------------------------------------------- | :----------------------------------------- |
| Commits, pull requests, releases and research                   | A skill, because the steps are fixed       |
| Tests, types, databases and other things some repositories lack | The repository's own `.agents/PROMPTS.md`  |
| A hunt for leaked secrets                                       | A scanner, which does not wait to be asked |
| "Fix all bugs" and "act as a senior engineer"                   | Nowhere: no end point, or no measured gain |

---

## ✍️ What A Good Prompt Holds

| Part                                       | Support                                                                                                                                                                                     | Limit                                                                 |
| :----------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :-------------------------------------------------------------------- |
| **The result wanted**                      | Leaving it out of bug requests cost 8.0 points of solved tasks. Leaving out the steps, environment and other details made no clear difference ([RealSWE](https://arxiv.org/abs/2608.27831)) | It has to come from the person's words                                |
| **Whether files may change**               | Vendors agree on it                                                                                                                                                                         | Only a tool's permission settings can enforce it                      |
| **The extras to leave out, by name**       | 40% less was built beyond the request ([study](https://arxiv.org/abs/2612.04613))                                                                                                           | Solved tasks fell on one model and rose on another                    |
| **Leave to stop when nothing needs doing** | Correct stopping rose from 65.0% to 80.5%, and from 60.5% to 88.5% ([FixedBench](https://arxiv.org/abs/2605.07769))                                                                         | So did wrong stopping on half-finished work, so add "finish the rest" |
| **The proof, and what was not checked**    | Reports that could be trusted rose from 77% to 96% ([MergeReady-Bench](https://arxiv.org/abs/2612.02506))                                                                                   | It makes reports honest, not work finished                            |

- **Leave out personas, capitals, "be thorough" and "think hard".** Anthropic says to delete the
  last three ([Anthropic](https://claude.dev/blog/rethinking-claude-code-best-practices/)), and
  expert personas did not improve accuracy on hard questions
  ([Wharton](https://arxiv.org/abs/2512.05858)).
- **Keep it compact.** Compact and standard skills gained 19.0 and 21.5 points, where exhaustive
  ones gained 0.7 ([SkillsBench](https://arxiv.org/abs/2602.12670)). No study sets a length for a
  prompt.
- **Give the reason beside the result.** Both raised the share of solved tasks, and most real
  requests leave both out ([RealSWE](https://arxiv.org/abs/2608.27831)).
- **Have it look before it asks.** Of 100 real sessions, 56% began with a request that left out
  something needed, and 52% of the useful details that came later could have been found in the
  project ([TiGanEval](https://arxiv.org/abs/2610.17757)). For the rest, asking raised results by up
  to 74% on tasks made vague on purpose ([Ambig-SWE](https://arxiv.org/abs/2502.13069)).
- **Let no two lines clash.** As instructions were stacked up to twenty, the share followed fell
  from about 96% to as low as 20%, mostly through pairs that conflict
  ([study](https://arxiv.org/abs/2608.02639)).
- **Give an order, not a condition.** Rules worded as "if" were followed less often, across four
  pairs of tool and model ([study](https://arxiv.org/abs/2611.04367)).
- **Don't ask a review to find everything.** More real problems then come with more false ones
  ([CR-Bench](https://arxiv.org/abs/2603.11078)).
- **Do not repeat the standing rules.** The exception is "change nothing" in a review or an audit,
  because an agent may read "review" as leave to edit.
- **Leave no blank to fill in.** Say where the agent finds each detail, and have it ask one question
  at a time where the result depends on what the person wants. This is the owner's decision, and was
  not measured.

---

## 🎯 How An Agent Finds The Right One

**Only a firm rule works.** This was tried in Claude Code, on 16 hurried requests, twice each:

| How the agent met the prompts                   | Checks passed | Named or used a prompt |
| :---------------------------------------------- | ------------: | ---------------------: |
| No rule about prompts                           |      22 of 32 |                      0 |
| A mild rule, last in the list                   |      23 of 32 |                5 of 32 |
| A firm rule, first in the list                  |      28 of 32 |               31 of 32 |
| A firm rule, with the list of prompts beside it |      26 of 32 |               31 of 32 |
| The prompt pasted in by hand                    |      30 of 32 |                    All |

- **Skills show the same.** By default a skill went unopened in 56% of cases, and an explicit
  instruction raised its use to over 95%
  ([Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)).
- **The gain in results is a direction, not a proof.** 28 against 22 of 32 could be chance.
- **The person's words win.** With "don't touch the tests folder" in the request, the agent left the
  tests alone in 3 of 3 runs, although the prompt asked for a test.
- **Rules can clash.** Most failures with the list beside the rule were runs that stopped to ask for
  a higher effort level, as WORK-010 told them to. In a second trial on December 27, that rule no
  longer waited before work that changes nothing. All 26 larger requests then finished, 25 of them
  naming the right prompt, and 4 of 4 small edits used none.

---

## 🧪 Three Ideas That Changed Nothing Here

Each had a study behind it, and each was tried beside the present text and a one-line request:

- having the agent list where its plan departs from the request
  ([SatisFix](https://arxiv.org/abs/2611.16289));
- keeping the errors the documentation promises when fixing
  ([Green CI](https://arxiv.org/abs/2612.02421));
- looking for hidden errors and broken promises when reviewing, from the same study.

Every version passed 4 of 4 runs, so none was added. **The tasks were too easy to tell them apart**,
and the studies used harder ones. The first is the one to try again on long work.

---

## ❓ What Stays Unknown

- **Whether a list of prompts beats a one-line request** on today's models. No study found compares
  them.
- **How other agents behave.** The trials used one tool, one model and small throwaway repositories,
  and their checks were written for the prompts, which favors them.
- **Whether "works in any repository" holds.** It is judged, not measured, and most studies cover
  bug fixes in Python.

One run of a comparison can mislead. A trial of an instruction file first showed a 44% slowdown, and
the median of five runs showed a gain on both of its tasks
([AAIF](https://aaif.io/blog/measuring-agents-md-what-five-runs-show-that-one-doesn-t)).

Most of the papers are preprints, and several were read as abstracts only. The central figures were
confirmed again on the date above, but not every page cited here. The studies on reasons, questions,
clashes, conditions and repeated runs were read on December 28, 2026, most as abstracts.

---

## 🔗 See Also

- [Writing Prompts](../references/Writing-Prompts.md): what this comes to when you write one.
- [Rules For AI Agents](Rules-For-AI-Agents.md): how to word a rule, and what one cannot do.
- [Choosing Effort And Model](Choosing-Effort-And-Model.md): the rule that can make an agent wait.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**The person brings the intent, and the prompt brings the shape of the answer.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
