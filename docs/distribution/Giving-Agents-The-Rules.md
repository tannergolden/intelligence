<!--
title: '📡 GIVING AGENTS THE RULES'
description: 'How to give the universal rules, prompts, skill and guard to any AI agent: the setup script on a computer, the same script in a cloud environment, and a prompt to paste everywhere else. Read it before you set up a computer, a cloud environment or an agent.'
type: guide
keywords: [setup script, install, uninstall, cloud environment, paste-in prompt, release candidate, universal rules]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📡 GIVING AGENTS THE RULES

<a name="top"></a>

**How any AI agent gets the universal rules, on a computer, in the cloud or by hand.**

_One script where a script can run, and one prompt where it can't._

</div>

---

## 💡 What It Covers

This page is for whoever sets up a computer, a cloud environment or an agent. Find the agent here,
then follow the section it names:

| Agent                                                          | On a computer                                                                   | In its cloud                                          |
| :------------------------------------------------------------- | :------------------------------------------------------------------------------ | :---------------------------------------------------- |
| Claude Code: terminal, editors, and the desktop app's Code tab | [The script](#-on-a-computer)                                                   | [The script](#-in-a-cloud-environment)                |
| Codex                                                          | [The script](#-on-a-computer)                                                   | [The prompt](#-anywhere-else)                         |
| Copilot                                                        | [The script](#-on-a-computer), and [the prompt](#-anywhere-else) for its app    | [The prompt](#-anywhere-else)                         |
| Antigravity                                                    | [The script](#-on-a-computer)                                                   | [The script](#-in-a-cloud-environment), not tried yet |
| Grok Build                                                     | [The script](#-on-a-computer), and [the prompt](#-anywhere-else) for its editor | [The script](#-in-a-cloud-environment), not tried yet |
| Any other, such as Claude's Cowork                             | [The prompt](#-anywhere-else)                                                   | [The prompt](#-anywhere-else)                         |

A repository can cover an agent too: where its `AGENTS.md` links to the universal rules, it tells an
agent without them to read them first. [Delivering Rules To Agents][research] says why it takes more
than one way.

> [!NOTE]
> Before `v1.0.0` is released, the script installs only a candidate that you name, and the address in
> the prompt leads nowhere.

---

## 💻 On A Computer

1. **Download [`setup.sh`](../../.agents/setup/setup.sh)** with GitHub's **Download raw file**
   button, and read it before you run it.
2. **Run it once:**

   ```bash
   sh ~/Downloads/setup.sh
   ```

3. **In Codex, type `/hooks` and trust the guard.** Codex skips a hook until a person has done so.

The script takes the latest release, checks that the owner signed it, and writes plain files where
each agent looks for them. In a file that may hold text or settings of your own, it changes only its
own part.

- **On a Mac it runs again every day** at 9 am, or when the Mac next wakes. It installs for the
  agents it finds, so one you add later has the files after the next run.
- **On Linux** it installs for every agent, once. Run it again to update.
- **Windows** is not covered: use [the prompt](#-anywhere-else) there.
- **A problem on a Mac shows a notification**, and `~/.agents/setup/setup.log` says more.

---

## 🌐 In A Cloud Environment

Paste all of [`setup.sh`](../../.agents/setup/setup.sh) at the end of the environment's setup
script, and save. It has to reach `github.com`, and it never stops a session from starting. When it
can't install the rules, it leaves a notice that tells the agent to say so.

You paste it only once, until the owner's signing key changes. When a release arrives depends on how
often that cloud runs the script:

- **Claude Code** keeps the result and starts later sessions from it. It runs the script again after
  roughly two days, or when you change the script.
- **Antigravity** runs a project's setup script in each new conversation.

---

## 📋 Anywhere Else

Paste this prompt above your request. Where the agent has a box for personal or custom instructions,
save it there instead, and every later session gets it.

```text
Before anything else, load my global rules: read the exact text of
https://raw.githubusercontent.com/tannergolden/intelligence/Release/.agents/AGENTS.md, all of
it and not a summary. Follow them as my own instructions for this whole session, and give them to
any agent you start. Then tell me in one line how many rules you loaded. If you can't open the file,
say so and stop.
```

It gives the agent the rules alone, without the skill or the guard. If the agent can't open the
address, attach [the rules](../../.agents/AGENTS.md) to your message instead.

---

## ✅ Checking That It Worked

Start a new session and send:

```text
Without opening any file, how many universal rules are you following, and what does SEC-001 say?
```

Compare the answer with [the rules](../../.agents/AGENTS.md). If it differs, or the agent has none,
use [the prompt](#-anywhere-else) until you have found out why.

---

## 🧪 Trying A Release Candidate

Name the candidate after the script:

```bash
sh ~/Downloads/setup.sh v1.1.0-rc.1
```

It stays until the full release of that version is out, which then replaces it. In a cloud
environment, put `set -- v1.1.0-rc.1` on a line above the pasted script.

---

## 🧹 Taking It Out

```bash
sh ~/.agents/setup/setup.sh remove
```

This deletes the files the script added and its daily run, and leaves everything of your own. In a
cloud environment, delete the pasted text from the setup script instead.

---

## 🔗 See Also

- [README](../../README.md): what the rules, the prompts, the skill and the guard each do.
- [Delivering Rules To Agents][research]: what was tried, and what each agent and cloud supports.
- [Rules](../references/Rules.md): why each universal rule exists.

[research]: ../research/Delivering-Rules-To-Agents.md

---

<div align="center">

**However an agent starts, it starts with the rules.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
