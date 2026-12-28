<!--
title: '🧰 WRITING SKILLS'
description: 'What makes a skill for AI agents get opened and followed, whether one skill can cover many jobs, and what a trial of the shared skill showed. Read it before you add or change a skill.'
type: record
keywords: [skills, SKILL.md, follow-the-standards, WORK-007, description, name, progressive disclosure]
verified: 2026-12-28
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧰 WRITING SKILLS

<a name="top"></a>

**What makes a skill get opened, and what makes it worth following.**

_A skill nobody opens teaches nothing._

</div>

---

## 💡 The Question And The Answer

**What makes a good skill, and does the shared one meet that?**

A good skill is found by its name and description, holds only what an agent would get wrong without
it, and is tested with and without it. The usual failure is that no skill is opened at all.

The shared skill, [follow-the-standards](../../.agents/skills/follow-the-standards/SKILL.md), does
its job. Its one weak point is a name that lists no job, because some tools show an agent little
else. WORK-007 in the [universal rules](../../.agents/AGENTS.md) makes up for that by naming them.

---

## 🔎 Getting It Opened

- **The usual failure is opening nothing**, not opening the wrong skill
  ([Skill-Use](https://arxiv.org/html/2608.04828)).
- **The name can be all an agent sees.** Codex CLI has listed "only names and locations" by default
  since 0.176.0 ([OpenAI](https://learn.chatgpt.com/docs/build-skills)). Antigravity cuts its
  largest entries down to the name when its list is full
  ([Google](https://antigravity.google/docs/skills)).
- **The description says what the skill does and when to use it**, in at most 1,024 characters
  ([specification](https://agentskills.io/specification)). Name kinds of request. A list of sample
  phrases misses the next wording, as the trial below shows.
- **"Not for" lists are unsettled.** Google asks for them, and the studies disagree on whether they
  help. Add one only once a skill has been opened by mistake.

---

## ✍️ What To Put In It

| Practice                                                   | Support                                                                                                                                                                                    | Limit                                                        |
| :--------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------- |
| **Only what an agent gets wrong without it**               | 92 of 98 public coding skills made no significant difference ([SWE-Skills-Bench](https://arxiv.org/html/2603.15401))                                                                       | Skills picked for the task gained 16.6 points in SkillsBench |
| **Real tools, likely failures and harmful actions**        | These traits marked the more useful of two skills ([study](https://arxiv.org/html/2605.23899))                                                                                             | Asking a writer for them added only 1.55 points              |
| **Short**: under 500 lines and 5,000 tokens                | The [specification](https://agentskills.io/specification) asks for it. Claude Code keeps only the first 5,000 tokens after a summary ([Anthropic](https://code.claude.com/docs/en/skills)) | Studies of length compare different tasks                    |
| **Only `name` and `description` in the frontmatter**       | Every tool reads these two                                                                                                                                                                 | Other fields mean different things in different tools        |
| **A check or a hook for the step that must not be missed** | The best model met every process step in 28% of tasks ([SkillForgeBench](https://arxiv.org/html/2610.14918))                                                                               | A script can judge only some steps                           |

- **The format makes no difference.** Numbered steps, bullets, a checklist and prose did equally
  well ([study](https://arxiv.org/html/2605.23899)). It tested one skill on one benchmark.
- **A skill an agent writes for itself, unchecked, does harm.** It scored 8 to 11.5 points below no
  skill ([SkillsBench](https://arxiv.org/html/2602.12670)). Start from real work, and test it.

Most of these studies ran on models older than today's.

---

## 🧩 One Skill Or Many

Vendors advise one job for each skill ([OpenAI](https://learn.chatgpt.com/docs/build-skills),
[Google](https://antigravity.google/docs/skills)). No study found here compares the same content
both ways. A small trial here, one skill against ten, showed no difference.

**Inference:** one skill with a section for each job is sound as long as agents open it for every
job and read on to the right section. The trial below shows both. A section that grows, or that
agents miss, moves to a page of its own beside the skill.

---

## 🧪 A Trial Of The Shared Skill

It ran in Claude Code, on two Claude models, in throwaway repositories, with GitHub replaced by a
stand-in. A third of the 60 covered requests were fresh wordings, written before the present
description was tried.

| What the agent saw                             | Opened when it should | Opened when it should not |
| :--------------------------------------------- | --------------------: | ------------------------: |
| The skill with its earlier description         |              47 of 60 |                   0 of 32 |
| Its name alone, as in Codex                    |              15 of 40 |                   Not run |
| Its name alone, and the jobs named in WORK-007 |              53 of 60 |                   3 of 16 |
| The present skill and rule                     |              57 of 60 |                   0 of 32 |

Six jobs also ran to the end: two conflicts, a hotfix, a promotion's merge description, a release
and a bug. Each was scored on the state of the repository and the agent's answer.

| Skill            | Checks passed |
| :--------------- | ------------: |
| None             |     98 of 104 |
| Its earlier text |    104 of 104 |
| Its present text |      52 of 52 |

- **All six misses came from one model's release answers**, which left out the release candidate
  and the signed tag.
- **Agents without the skill did well because a rule sends them to the standards.** The skill
  mostly saves that search.
- **The checker marked five runs down wrongly.** They were read by hand, and count as passes here.

---

## ❓ What Stays Unknown

- **Whether Codex behaves the same.** Its list was imitated in Claude Code.
- **How Copilot, Antigravity and Grok Build behave.** Only their documentation was read.
- **Whether five sections' steps hold up**: opening a pull request, fixing a check, planning,
  reviewing and research. For those, the trial shows only that the skill opens.
- **Small differences.** With so few runs, two or three requests more or less prove nothing.

---

## 🔗 See Also

- [Rules](../references/Rules.md): the reason and the evidence for each rule.
- [Prompts For Any Repository](Prompts-For-Any-Repository.md): the same question for prompts.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**Name the job, keep it short, and test it both ways.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
