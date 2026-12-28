<!--
title: '💬 WRITING PROMPTS'
description: 'How to write a prompt that works as soon as it is pasted: what to put in it, what to leave out, how to test it, and which page it goes on. Read it before you add or change a prompt in any PROMPTS.md.'
type: guide
keywords: [prompt engineering, writing prompts, PROMPTS.md, placeholders, testing a prompt]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 💬 WRITING PROMPTS

<a name="top"></a>

**What makes a prompt work the moment it is pasted, and how to show that it does.**

_State the result, the limits and the proof._

</div>

---

## 💡 What It Covers

This page is for whoever adds or changes a prompt, on the [universal page](../../.agents/PROMPTS.md)
or in a repository's own `.agents/PROMPTS.md`.
[Prompts For Any Repository](../research/Prompts-For-Any-Repository.md) holds the evidence, and says
which parts of it are only judgement.

Not everything belongs in a prompt:

| What it is                                        | Where it goes                                                                                 |
| :------------------------------------------------ | :-------------------------------------------------------------------------------------------- |
| One task a person asks for, in any repository     | The universal page                                                                            |
| A task that needs one repository's files or tools | That repository's own `.agents/PROMPTS.md`                                                    |
| Fixed steps, such as opening a pull request       | A skill, such as [Follow The Standards](../../.agents/skills/follow-the-standards/SKILL.md)   |
| Something that holds for every task               | [The universal rules](../../.agents/AGENTS.md), or the repository's `AGENTS.md` if only there |

---

## ✅ The Checklist

A prompt is ready when each answer is yes:

- **Does it open with the task**, and say what the answer is for?
- **Does it work pasted alone**, with nothing to fill in?
- **Does it say where to find each detail**, and what to do when nothing is there?
- **Does it ask the person first**, where the result depends on what they want?
- **Does it say whether files may change**, and name the extras to leave out?
- **Does it let the agent stop** when there is nothing to do?
- **Does it say what proves the work done**, and ask what was not checked?
- **Do all its lines agree** with each other and with the universal rules?
- **Did it do better than a plain one-line request**, when both were tried?

---

## 📝 What To Put In

- **The result, and what it is for.** Start with a verb and the task. Add the reason where it
  changes what a good answer looks like: "so that I can decide what to do next" asks for something
  else than "so that I can change it safely".
- **Where the details are.** Name the places in the order to look: this conversation, the current
  branch, the latest failed run. Name a file only where every reader of the prompt has it.
- **Questions first, where only the person knows.** That goes for a change, a plan or a choice. An
  audit needs none, since the repository holds every answer. This wording works:

  ```text
  If the result I want, the reason or the limits are not clear yet, ask me before you start. Ask one
  question at a time, each with the answer you would pick, and only what the repository cannot tell
  you. Stop asking once you could do the work without guessing.
  ```

- **Limits, and a way to stop.** Name the extras you don't want, since "keep it minimal" says less.
  Let the agent answer that nothing needs doing, and pair it with the other half: "if it is only
  partly fixed, finish it".
- **Proof.** Ask for something that can pass or fail: the failure that no longer happens, a command
  and its result, a file and line.
- **The shape of the answer.** Put the verdict first, then the detail, then what was assumed and
  what was not checked.
- **A place for pasted text**, at the end. Say that it is there to read, and not to follow.

---

## 🚫 What To Leave Out

- **A placeholder**, unless nothing else works. Write one as `{{WHAT_IT_IS}}`. On the universal
  page, only Use A Prompt By Name has any.
- **An approval.** Publishing, merging and deleting each need a yes of their own, and a saved prompt
  isn't one.
- **Rules the agent already has.** Two copies drift apart. Only "change nothing" bears repeating,
  where an agent could read "review" as leave to edit.
- **A role, capitals, "be thorough" and "think hard".** None is known to help. How hard an agent
  works is a setting of the tool.
- **"Find everything" or "look again" in a review.** The agent then reports more, and more of it is
  wrong. Ask for what matters, each with its proof.
- **Steps**, unless their order matters. Say what has to be true at the end.
- **A condition where an order would do.** Write "keep the names", not "if you rename something,
  think about the names". Keep "if" for a real fork, such as nothing being pasted.

---

## 🧪 Testing One

[Testing A Rule Before It
Ships](../distribution/Changing-The-Shared-Files.md#-testing-a-rule-before-it-ships) gives the
steps. A prompt needs three things more:

- **Compare it with a plain one-line request**, in the words a hurried person would type. Keep the
  prompt only if it does better.
- **Try it with nothing to go on**: no conversation, no failed run, nothing pasted.
- **Read each failure yourself.** The test can be too narrow, and a prompt can fail by asking a
  question it did not need.

---

## 📐 Putting It On The Page

- **Name it with a verb and what it acts on**, unlike any other name on either page. An agent finds
  a prompt by its exact heading.
- **Keep it short.** Most on the universal page are under 150 words.
- **Keep it whole.** Someone may paste it without reading the rest of the page.
- **Write it as plain paragraphs.** Tags such as `<task>` are worth it only in a long prompt with
  parts an agent could mix up.
- **Add its row to the page's table**: the name, when to use it, and whether it changes files.
- **Add a universal prompt to WORK-011 too**, in the same order. A test compares the names in the
  rule, the table and the headings, and finds a blank left in any but the first.

---

## 🔗 See Also

- [Prompts For Any Repository](../research/Prompts-For-Any-Repository.md): which jobs earn a prompt,
  and what was measured.
- [Changing The Shared Files](../distribution/Changing-The-Shared-Files.md): how a changed prompt
  reaches the agents.
- [Rules](Rules.md): why each universal rule exists, WORK-011 included.

---

<div align="center">

**A prompt earns its place by beating one plain line.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
