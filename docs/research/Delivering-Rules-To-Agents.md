<!--
title: '📬 DELIVERING RULES TO AGENTS'
description: 'How shared rules and skills can reach each AI coding agent, on a computer and in the cloud, why no standard does it yet, and where AGENTS.md has to live. Read it before you change how an agent gets the universal rules.'
type: record
keywords: [AGENTS.md, .agents folder, plugins, skills, setup script, global rules, delivery, supply chain]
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

So the rules need a few ways in, all fed from one source:

1. **Claude Code gets a plugin** on the owner's account, which reaches a computer and the cloud, and
   updates itself.
2. **Other tools on a computer get a script** that runs once a day and keeps their global files the
   same as the latest release.
3. **Everything else follows a link** in each repository's `AGENTS.md`, which is the safety net.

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

| Tool           | Reads `.agents/AGENTS.md`? | Why                                                                                                                                                                                                                      |
| :------------- | :------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Claude Code    | No                         | It does not read "anything under a `.agents/` directory" as instructions ([Claude Code](https://code.claude.com/docs/en/memory)). In a trial it loaded the root file in 3 of 3 runs, and the one in `.agents/` in 0 of 3 |
| Codex          | No                         | It looks in the folders from the root down to the one it works in ([Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md))                                                                                |
| Grok Build     | No                         | It searches in the same order ([Grok Build](https://docs.grok.com/build/features/project-rules))                                                                                                                         |
| GitHub Copilot | Not reliably               | It uses the nearest file above the one it changes, so a file in `.agents/` should not cover the rest ([GitHub](https://docs.github.com/en/copilot/reference/custom-instructions-support))                                |
| Antigravity    | Yes                        | Its documentation lists that path ([Antigravity](https://antigravity.google/docs/rules/))                                                                                                                                |

---

## 📦 Why A Plugin For Claude Code

- **It goes where the account goes.** Such plugins load "in Cowork sessions, cloud sessions, and
  terminal sessions where you sign in with your claude.ai account"
  ([Claude Code](https://code.claude.com/docs/en/plugins/loading)).
- **It updates itself.** Updates arrive "on your account automatically, with nothing to accept"
  ([Claude](https://claude.com/docs/plugins/overview)).
- **It can carry the rules, though not as a file.** A script in it prints them when a session
  starts, up to 10,000 characters ([Claude Code](https://code.claude.com/docs/en/hooks)).

In a trial on one computer, a plugin made from a release tag gave a session and its helper agent
every rule, quoted word for word, and gave them only the released text.

---

## 🖥️ Why A Daily Script For The Others

Each of the other tools has plugins too, but they differ in what they carry and in how they update:

- **Codex** would need a start script for the rules, and skips a changed one until a person trusts
  it ([Codex](https://learn.chatgpt.com/docs/hooks)). So a change to the rules could drop all of
  them without a word.
- **Antigravity** loads a plugin's `rules/AGENTS.md` as a rule that is always on
  ([Antigravity](https://antigravity.google/docs/build-plugins)), but no automatic update was found
  in its documentation.
- **Grok Build**'s terminal ignores what a start script prints
  ([Grok Build](https://docs.grok.com/build/features/hooks)).
- **Copilot**'s plugins carry rules and can update themselves
  ([GitHub](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference)).
  They would work, as a second method to look after.

Global files work in all of them, by their documentation, so one script that writes those files is
the least to maintain.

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
- **Have the daily script check each release's signature** against the owner's key.
- **Refuse text that people cannot see**, since it is a known way to smuggle in instructions.
- **Keep the owner's merge as the gate**, so that nothing reaches an agent before it is released.

---

## 🗂️ Why Not A Copy In Every Repository

It is the only method that all five tools document, on a computer and in the cloud. It also costs a
pull request in every repository for every release, and the rules load twice wherever a global copy
exists too. It stays the fallback if the link proves unreliable outside Claude Code.

---

## ❓ What Stays Unknown

- **Whether the plugin works through an account.** It was tried on one computer only.
- **How every tool but Claude Code behaves.** For those, this rests on their documentation.
- **Whether Codex in the cloud reads a global file** that a setup script wrote. Its documentation
  does not say.

---

## 🔗 See Also

- [Rules For AI Agents](Rules-For-AI-Agents.md): what a written rule can and cannot do.
- [README](../../README.md#-where-this-is-going): the promise to move to a standard once one exists.
- [Research](README.md): the other reports, and how to recheck one.

---

<div align="center">

**One source, many ways in, until there is a standard.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
