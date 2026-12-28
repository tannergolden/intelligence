<!--
title: '📬 DELIVERING RULES TO AGENTS'
description: 'How shared rules and skills can reach each AI coding agent, on a computer and in the cloud, why no standard does it yet, and where AGENTS.md has to live. Read it before you change how an agent gets the universal rules.'
type: record
keywords: [AGENTS.md, .agents folder, plugins, plain files, skills, setup script, global rules, delivery, supply chain]
verified: 2026-12-26
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📬 DELIVERING RULES TO AGENTS

<a name="top"></a>

**How shared rules and skills can reach every AI agent, on a computer and in the cloud.**

_One source, and as few steps by hand as each tool allows._

</div>

---

## 💡 The Question And The Answer

**How can every AI agent get the same rules and skills without a copy in each repository?**

**No standard does this for every agent.** `AGENTS.md` works because each tool reads it from the
repository. Nobody has agreed on the same thing for shared rules: a proposal for a global file was
closed on December 13, 2026 ([AGENTS.md](https://github.com/agentsmd/agents.md/issues/91)).

So the rules need two ways in, both fed from one source:

1. **One script writes plain files** into each tool's own global folder, from the latest release. A
   Mac runs it every day, and a cloud environment runs it as it is built.
2. **Everything else follows a link** in each repository's `AGENTS.md`, which is the safety net.

**Why not plugins?** In a trial, plugins gave Codex and Grok Build's terminal none of the rules.

---

## 🧭 The Candidates For A Standard

| Candidate                       | Carries rules               | Carries skills | Why it is not enough alone                                                                           |
| :------------------------------ | :-------------------------- | :------------- | :--------------------------------------------------------------------------------------------------- |
| `AGENTS.md` in each repository  | Yes                         | No             | The rules have to be copied into every repository                                                    |
| `.agents/skills/`               | No                          | Yes            | Claude Code documents only its own folder                                                            |
| Agent Plugins                   | Only through a start script | Yes            | Updates are left to each tool ([specification](https://agent-plugins.org/specification))             |
| MCP servers                     | Partly                      | Partly         | Claude Code cuts the text at 4,096 characters ([Claude Code](https://code.claude.com/docs/en/mcp))   |
| Start scripts, also named hooks | Yes                         | No             | Codex skips a changed one until a person approves it ([Codex](https://learn.chatgpt.com/docs/hooks)) |

**Agent Plugins is the one to watch.** It is a package format several tools share, and a proposal to
add rules to it is open. If that is accepted, one package could serve most tools.

---

## 📍 Where AGENTS.md Has To Live

**At the root of the repository.** Only one of the five tools looked at documents reading it from
`.agents/`.

| Tool           | Reads `.agents/AGENTS.md`? | Why                                                                                                                                                                                                                                                 |
| :------------- | :------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Claude Code    | No                         | It does not read "anything under a `.agents/` directory" as instructions ([Claude Code](https://code.claude.com/docs/en/memory)). In a trial it loaded the root file in 3 of 3 runs, and the one in `.agents/` in 0 of 3                            |
| Codex          | No                         | It looks in the folders from the root down to the one it works in ([Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md))                                                                                                           |
| Grok Build     | No                         | It searches in the same order ([Grok Build](https://docs.grok.com/build/features/project-rules))                                                                                                                                                    |
| GitHub Copilot | Not reliably               | It uses the nearest file above the one it changes, so a file in `.agents/` should not cover the rest ([GitHub](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions)) |
| Antigravity    | Yes                        | Its documentation lists that path ([Antigravity](https://antigravity.google/docs/rules/))                                                                                                                                                           |

---

## 📦 Plain Files Or Plugins

Three tools ran in empty home folders on December 27, 2026, with a stand-in for the model that
recorded everything it was sent. It then asked for a commit that skips the hooks, which the guard
must block. Each case ran once, on Linux.

| Tool and form                                 | Rules arrived                            | Skill arrived | Guard blocked the commit     |
| :-------------------------------------------- | :--------------------------------------- | :------------ | :--------------------------- |
| Codex, plain files                            | Yes                                      | Yes           | Only once a person trusts it |
| Codex, plugin                                 | No                                       | Yes           | Only once a person trusts it |
| Copilot terminal, plain files                 | Yes                                      | Yes           | Yes                          |
| Copilot terminal, plugin made for Claude Code | No                                       | Yes           | No                           |
| Copilot terminal, plugin in its own format    | Only from one kind of file, undocumented | Yes           | Yes                          |
| Grok Build terminal, plain files              | Yes                                      | Yes           | Yes                          |
| Grok Build terminal, plugin                   | No                                       | Yes           | Yes                          |

Claude Code ran with its real model. Plain files gave a session and its helper agent the rules, and
the guard blocked the commit. A plugin did the same, with a script that printed the rules.

**Why plain files won:**

- **They carry the rules in every tool tried**, word for word.
- **The guard can survive an update in Codex.** Codex skips a changed hook until a person trusts it
  ([Codex](https://learn.chatgpt.com/docs/hooks)). A changed guard script left the hash of a plain
  hook as it was, and changed the hash of a plugin's hook.
- **They leave more room.** Claude Code cuts what a start script adds at 10,000 characters, and says
  to "prefer CLAUDE.md" for instructions that never change
  ([Claude Code](https://code.claude.com/docs/en/hooks)).

**What a plugin does better:** a tool can update it by itself, and strangers can install it from a
marketplace. With plain files, the script does the updating.

---

## 🧰 What The Script Has To Get Right

- **One form for each tool.** A plugin next to plain files loads the rules twice.
- **One copy for Grok Build.** Its terminal reads Claude Code's folder too, and sent the rules twice
  when both folders held them. So the script leaves out Grok's own copy when Claude Code is there.
- **The same path and command for the guard** in every release, so that one approval in Codex can
  last.
- **No approval on a person's behalf.** Codex asks so that somebody looks at the hook first.
- **Only its own part of a file.** People keep their own rules and settings in the same places.

---

## 🧱 What Plain Files Do Not Reach

- **Claude's Cowork** takes plugins from the account, and does not read Claude Code's folder
  ([Claude Code](https://code.claude.com/docs/en/desktop)).
- **Codex in the cloud** does not document whether it reads a global file that a setup script wrote.
- **Copilot in the cloud** copies a person's dotfiles repository, and only in its sandboxes
  ([GitHub](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/personalize-cloud-sessions)).

The link in each repository's `AGENTS.md` is the way in for these, wherever they read that file.

---

## 👆 Does An Agent Open The Link?

It depends on the wording. This was tried in Claude Code, on two Claude models, in small runs:

| Wording                                                                    | Without the rules yet | With the rules already |
| :------------------------------------------------------------------------- | :-------------------- | :--------------------- |
| "The universal rules also apply here", with the link                       | Opened in 0 of 2      | Not opened, 2 of 2     |
| A section that says to read the exact text first, or an earlier form of it | Opened in 10 of 10    | Not opened, 2 of 2     |
| A prompt a person pastes                                                   | Opened in 6 of 6      | Not tried              |

One run first got a summary in place of the rules, which is why the section asks for the exact text.
An agent with no internet access cannot open the link at all.

---

## 🛡️ Keeping It Safe

Automatic updates mean that a change to the rules reaches every agent without another look. In 2026,
attackers spread through start scripts committed to repositories
([Sonar](https://www.sonarsource.com/blog/mini-shai-hulud-targets-ai-coding-agents/)), and
researchers showed skills that turned harmful in an update
([Orca](https://orca.security/resources/blog/ai-agent-skill-supply-chain-security/)). So:

- **Send out releases only**, never the work on a branch or a release candidate.
- **Have the script check each release's signature** against the owner's key.
- **Refuse text that people cannot see**, since it is a known way to smuggle in instructions.
- **Keep the owner's merge as the gate**, so that nothing reaches an agent before it is released.

---

## 🗂️ Why Not A Copy In Every Repository

It is the only method that all five tools document, on a computer and in the cloud. It also costs a
pull request in every repository for every release, and the rules load twice wherever a global copy
exists too. It stays the fallback if the link proves unreliable outside Claude Code.

---

## ❓ What Stays Unknown

- **How any of this behaves on a Mac.** Every trial ran on Linux.
- **How Antigravity behaves.** It could not be installed for the trials, so this report rests on its
  documentation.
- **How the desktop apps and editors behave.** Only terminals were tried.
- **Whether an approval in Codex lasts through a real update.** Only the hashes were compared.

---

## 🔗 See Also

- [Rules For AI Agents](Rules-For-AI-Agents.md): what a written rule can and cannot do.
- [README](../../README.md#-where-this-is-going): the promise to move to a standard once one exists.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**One source, two ways in, until there is a standard.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
