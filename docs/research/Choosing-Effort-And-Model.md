<!--
title: '🎚️ CHOOSING EFFORT AND MODEL'
description: 'Whether an AI agent should tell its user which effort level and model a task needs, and how to word a rule that makes the advice sound. Read it before you change WORK-010.'
type: record
keywords: [effort level, model choice, reasoning effort, WORK-010, quality, cost]
verified: 2026-12-26
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🎚️ CHOOSING EFFORT AND MODEL

<a name="top"></a>

**Whether an agent should say which effort level and model a task needs.**

_When unsure, the higher level is the safe mistake._

</div>

---

## 💡 The Question And The Answer

**Should an agent tell its user, before it starts, which effort level and model a task needs?**

Yes, if the rule gives fixed criteria, asks for one line the user can see, and always leans toward
the higher level. Left to judge freely, agents choose badly.

WORK-010 in the [universal rules](../../.agents/AGENTS.md) follows from this. It names no tool,
model or level, so it holds when a vendor renames them.

---

## 📚 What The Sources Say

- **Agents do not judge this well alone.** Asked to pick a level from a task's description, models
  had "no consistent cost-accuracy advantage over random allocation"
  ([study](https://arxiv.org/html/2610.34491)). The study gave them no criteria, so it does not test
  a rule like this one.
- **A higher level after a failed check works.** In the same study, starting at the lowest level and
  retrying failures at the highest matched or beat always using the highest. It needs a check that
  can be trusted.
- **The criteria follow a vendor's.** Claude Code gives `medium` for clear everyday work, `high`
  where checking matters or edge cases are likely, and `max` for hard problems, with a warning that
  it is "prone to overthinking" ([Claude Code](https://code.claude.com/docs/en/model-config)).
- **Effort comes before another model.** Tuning it "often works better than switching models"
  ([Anthropic](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)).
- **The start of a session is the cheap moment.** A change of model in a long session loses the
  cached conversation ([Claude Code](https://code.claude.com/docs/en/prompt-caching)).

---

## 🧪 This Account's Own Test

Ten made-up tasks, one run each, in Claude Code: two small, four clear and four hard. Each wording
ran on one Claude model, at `medium` and at `max`.

| Wording                                                        | What happened                                                                                                                                                       |
| :------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Open: "say which model and effort suit it best"                | Always answered, but put a bug about money on a smaller model at `medium` both times, and never waited                                                              |
| Fixed criteria, with level names, and speak only on a mismatch | At `medium` it missed three of the four hard tasks, because it could not read its own level                                                                         |
| No names of tools or levels, and speak only on a mismatch      | Silent on 19 of 20, including three of the four hard tasks at `medium`                                                                                              |
| **No names of tools or levels, and always one line**           | The right level on all 16 larger tasks, and silent on all 4 small ones. At `medium` it waited on the four hard tasks and on nothing else. At `max` it never stopped |

On a smaller Claude model at `medium`, the last wording named the right level on three of the four
hard tasks and waited on two. It missed a bug hunt, and said nothing on the four clear tasks.

**Inference:** an agent often cannot see its own level, so a rule that speaks only on a mismatch
stays silent when it matters. One line every time is what makes it work.

---

## ❓ What Stays Unknown

- **Whether an agent waits before a change.** Beside a rule that sends it to a ready-made prompt, no
  run of 12 waited, though 5 named a higher level. Nobody was there to answer, which the rule
  allows for, so this proves little either way.
- **How other agents behave.** The test covered Claude Code only, with one run for each task.
- **Whether following the advice gives better work.** The test shows that it fits the criteria, and
  no more.
- **What the line is worth without a person to act on it.** An agent cannot change its own level, so
  a sound default in each tool's settings is still the main safeguard.

---

## 🔗 See Also

- [Rules](../references/Rules.md): the reason and the evidence for each rule.
- [Saving Tokens](Saving-Tokens.md): what a lower level saves, and what it can cost.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**Name the level once, before the work begins.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
