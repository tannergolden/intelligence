<!--
title: '🤝 HANDING WORK TO SUBAGENTS'
description: 'When handing work to subagents pays, which model and effort level each one should get, and how to check what comes back, from published studies and a trial. Read it before you change WORK-008 or its skill.'
type: record
keywords: [subagents, helper agents, orchestrator, model tier, effort level, delegation, WORK-008]
verified: 2026-12-28
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🤝 HANDING WORK TO SUBAGENTS

<a name="top"></a>

**When a handoff pays, and which model should take the work.**

_It spares one model, and it is rarely free._

</div>

---

## 💡 The Question And The Answer

**Does it save usage or time to hand work to subagents on a smaller model, without making the work
worse?**

It saves the main model's usage. On the job tried here, it raised total usage and took longer. Each
subagent has to read its way in, and its work then needs a check. That can pay on work too large for
one session, or when the main model is the scarce one.

WORK-008 in the [universal rules](../../.agents/AGENTS.md) sets the limits, and
[Hand Work To Subagents](../../.agents/skills/hand-work-to-subagents/SKILL.md) gives the steps.

---

## 🔎 What Studies Found

- **More agents seldom solve more.** With code changes, a system of several agents solved 1.2 to 3.0
  points less than a single one on each of four models. Only one of the four differences was clear
  ([study](https://arxiv.org/html/2612.28759v1)).
- **Working side by side costs more.** Across three coding agents, it used 1.41 to 3.31 times the
  tokens. Solved tasks changed by between 11.9 points down and 2.3 up. Long jobs gained most
  ([study](https://arxiv.org/html/2610.10263)).
- **It can pay on a very large job.** Anthropic had one model look for planted faults in a job of
  about 22 million tokens. Helpers one size down matched its score for 31% less. Helpers two sizes
  down cost far less and found clearly fewer
  ([Anthropic](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)).
- **Fresh eyes help a review.** A session that had not written the code found more faults in it than
  the one that had ([study](https://arxiv.org/html/2603.12123v1)).
- **A weaker reviewer can do harm.** One lowered a stronger model's correct answers from 91.4% to
  82.8%, and the stronger one raised the weaker one's from 71.6% to 89.7%. Neither could run tests
  ([study](https://arxiv.org/html/2607.21656v1)).
- **A weaker helper is easier to fool.** Strong models that read the files themselves took over a
  forged record in 1 of 180 runs at most. Through a weaker helper it was 20 to 75 of 180. A warning
  that the files may be wrong, or reading the record itself, nearly ended that
  ([study](https://arxiv.org/html/2611.17520)).
- **A report needs its evidence.** Of the three parts of a helper's report one study took out in
  turn, losing the evidence did the most harm ([study](https://arxiv.org/html/2610.13485)).
- **A fresh start can beat a handover.** Passing a weaker model's whole history to a stronger one
  won back less than half of the difference between them
  ([study](https://arxiv.org/html/2608.24358v1)).

Most of these studies ran on models older than today's.

---

## 🧪 A Trial On One Job

One job with four parts: two scripts with hidden bugs, a page and a small feature. A script scored
it. It ran in Claude Code, with the larger model leading helpers one size down. Usage is counted at
list prices, against that model working alone at medium effort.

| Setup                                     | Runs | Main model's usage | Total usage      | Time            |
| :---------------------------------------- | ---: | :----------------- | :--------------- | :-------------- |
| One agent, no helpers                     |    2 | 1                  | 1                | 1               |
| One helper for the work, one for checking |    2 | About a third      | 1.5 to 1.9 times | About 2.5 times |
| Two or three makers side by side          |    2 | About half         | 2.3 to 2.7 times | 2.3 to 3 times  |
| Nine helpers                              |    1 | Three quarters     | 3.2 times        | 3.7 times       |

- **Every run got all four parts right**, so the job was too easy to tell the setups apart on
  quality.
- **The check took about as long as one agent needed for the whole job.** It also caught a mistake
  in a fresh page in both runs of another version.

**Does a smaller model do the work as well?** Three sizes of model each worked alone:

| Job                                         | Large    | Middle   | Small    |
| :------------------------------------------ | :------- | :------- | :------- |
| Find 10 subtle bugs, nine runs each         | 87 of 90 | 85 of 90 | 43 of 90 |
| Write a feature or fix bugs that tests show | 9 of 9   | 8 of 8   | 8 of 8   |

**Inference:** a test that shows the fault makes the size of the model matter less. Work that rests
on judgement should stay off the lightest one.

---

## 🎯 Choosing The Model And Effort

- **Two models picked a fitting pair in all 192 answers** about 24 kinds of job. Some were
  disguised, such as "list the bugs", which is a review and not a lookup. They named their choice,
  and started nothing.
- **All 33 real sessions kept their helpers inside the limits**, with a slightly earlier wording.
- **Five of six sessions moved work up a size after its second failure**, and none after its first.
  The sixth fixed the bug itself.

**Judgement:** the limits of one size up, two sizes down and two failures. No study found here
tested them.

---

## ❓ What Stays Unknown

- **At what size of job a handoff starts to save.** Only one size was tried with these texts.
- **Whether quality holds on harder jobs.** Two runs of each setup can't show a small loss.
- **How Codex, Copilot, Antigravity and Grok Build behave.** Only their documentation was read.
- **What a subscription counts.** Its limits need not follow list prices.

---

## 🔗 See Also

- [Rules](../references/Rules.md): the reason and the evidence for each rule.
- [Saving Tokens](Saving-Tokens.md): what else saves usage, and what does harm.
- [Choosing Effort And Model](Choosing-Effort-And-Model.md): the same question for your own session.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**Hand off to spare a model, not to save the total.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
