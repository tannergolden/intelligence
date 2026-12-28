<!--
title: '🚢 CHANGING THE SHARED FILES'
description: 'How to change what every agent receives: testing a rule before it ships, choosing the version, cutting the release, when each agent gets it, and how to take a bad one back. Read it before you change a rule, a prompt, the skill, the guard or the setup script, or cut a release.'
type: guide
keywords: [changing a rule, testing a rule, semantic versioning, release candidate, signed tag, rollback]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🚢 CHANGING THE SHARED FILES

<a name="top"></a>

**How a change here is tested, released and taken up by every agent, and how to take it back.**

_One word changed here is a word changed everywhere._

</div>

---

## 💡 What Reaches Whom, And When

No agent reads a branch you work on. A change arrives in one of these ways:

| Who takes it                                                    | What it gets                                  | When                                                                                |
| :-------------------------------------------------------------- | :-------------------------------------------- | :---------------------------------------------------------------------------------- |
| An agent that follows the link in an `AGENTS.md`, or the prompt | The rules                                     | As soon as the promotion merges into `Release`                                      |
| A Mac with the setup script                                     | The rules, the prompts, the skills, the guard | The day after you push the release's signed tag, at 9 am or when the Mac next wakes |
| A cloud environment with the setup script                       | The same                                      | The next time that cloud runs the script                                            |
| A repository that calls the shared check                        | The check                                     | When it moves its pin to the release                                                |

So the pushed tag is what installs a release, not the published notes. Read them through before you
push it.

---

## 🧪 Testing A Rule Before It Ships

A rule costs every session of every agent, and one that sounds right may change nothing. So compare
the two before you change one:

1. **Name the failure** the rule answers, and write requests that invite it. Add one or two where
   the rule should make no difference.
2. **Use an agent without the installed rules**, such as one in a cloud environment that lacks the
   script. Rules it already has would hide the difference.
3. **Send each request in a session of its own**, once with the wording as it is and once with the
   change. Do that at least five times each, since one answer proves little.
4. **Count** how often each wording failed. Look at the harmless requests too, for work the change
   made slower or stopped.
5. **Record the counts, the agent and the date** in the rule's row in
   [Rules](../references/Rules.md). Where nobody tested it, the row says Judgement.

A rule that has to hold needs more than words: a setting, a check, or the
[guard](../../.agents/hooks/intelligence-guard.py). Test a prompt or a skill the same way, with
the request a person would really type.

---

## 🔢 Choosing The Version

Each pull request's title sets how far it moves the version, as [Version Numbers][version-numbers]
sets out. Here that means:

| Change                                                                       | Title starts                          | Version |
| :--------------------------------------------------------------------------- | :------------------------------------ | :------ |
| A rule, a prompt or a skill step is added or dropped, or asks something else | `feat`                                | MINOR   |
| The guard blocks more, or the shared check finds more                        | `feat`                                | MINOR   |
| The same meaning in better words, or a fault put right                       | `fix`, `docs`                         | PATCH   |
| Something breaks until a person acts, as below                               | `!`, with a `BREAKING CHANGE:` footer | MAJOR   |

A change to a shared file counts as at least a PATCH, whatever its title's type. The callers name
those files as `shipped-paths`, so a file that ships from elsewhere has to be added there.

No check here can see a breaking change, so mark these by hand:

- **The words of the Universal Rules section, or the path of `.agents/AGENTS.md`.** Every
  repository's link and [check](Agent-Files.md) depend on both.
- **The name of the shared check or its job**, which a ruleset may require.
- **The path of the guard, or the command that runs it.** Codex skips a changed hook until its user
  approves it again.
- **The path of `install.py`, or what it takes.** Every pasted copy of the setup script calls it.
- **The signing key.** Every cloud environment needs the script pasted again. Change it in a release
  that the old key still signs, so that each Mac takes the change by itself.
- **The name of a prompt that other repositories link to**, such as Use A Prompt By Name.

---

## 🚀 Cutting A Release

[Cutting A Release][cutting] sets the steps, and [`.github`][rollout] shows them in full. Here they
run as follows:

1. **Promote** `Development` into `Preview` by pull request, with a merge commit.
2. **Tag** that merge commit as a candidate, such as `v1.2.0-rc.1`, with a signed tag. Push it, then
   publish the draft that 🏷️ Release Tag makes.
3. **Install the candidate** on one computer and in one cloud environment, as
   [Trying A Release Candidate](Giving-Agents-The-Rules.md#-trying-a-release-candidate) says. Ask an
   agent in each the question from
   [Checking That It Worked](Giving-Agents-The-Rules.md#-checking-that-it-worked). Where the shared
   check changed, pin one repository to the candidate.
4. **Work with it** for as long as the [README](../../README.md#-releases) says. A fix means another
   candidate, which starts the time again.
5. **Promote** `Preview` into `Release`, with a merge commit. Tag that commit with the release's
   version at once, since agents that follow the link have the words from the moment it merges.
6. **Publish** the draft once its notes read right. Name each rule that was added, dropped or
   changed by its ID, so that a repository can check its own Overrides against them.

Sign each tag with the owner's key. The setup script refuses any other, and keeps the release it
has.

---

## 🧯 Taking A Release Back

A Mac takes only a later version, so deleting a release or its tag brings nothing back. It makes
each Mac that has it warn that the latest release is older than its own. Go forward instead:

1. **Undo the change on `hotfix/<topic>`**, cut from `Release`, and squash its pull request into
   `Release`. Agents that follow the link are right again from here.
2. **Tag and publish it as the next patch.** Each Mac installs it by itself.
3. **Bring it back to `Development`**, as [Hotfixes][hotfixes] sets out.

One computer can go back sooner. Name the last good release, and it stays until the next daily run:

```bash
sh ~/.agents/setup/setup.sh v1.1.0
```

---

## 🔗 See Also

- [Rules](../references/Rules.md): why each rule exists, and what tested it.
- [Giving Agents The Rules](Giving-Agents-The-Rules.md): how an agent gets a release in the first
  place.
- [Agent Files](Agent-Files.md): what the shared check holds each repository to.

[version-numbers]: https://github.com/tannergolden/standards/blob/HEAD/docs/distribution/Releases-&-Versioning.md#-version-numbers
[cutting]: https://github.com/tannergolden/standards/blob/HEAD/docs/distribution/Releases-&-Versioning.md#-cutting-a-release
[hotfixes]: https://github.com/tannergolden/standards/blob/HEAD/docs/distribution/Releases-&-Versioning.md#hotfixes
[rollout]: https://github.com/tannergolden/.github/blob/HEAD/docs/distribution/Versioning-&-Rollout.md#-cutting-a-release

---

<div align="center">

**Tested before it ships, signed when it does, and easy to follow back.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
