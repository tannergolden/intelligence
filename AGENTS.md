<!-- markdownlint-disable MD041 -->

<div align="center">

# 🤖 Agent Instructions

<a name="top"></a>

**How an agent works on what every repository on the account shares.**

_A rule earns its place by changing what an agent does._

</div>

---

## 🤝 Universal Rules

The owner's [universal rules](.agents/AGENTS.md) bind every agent here. If rule SEC-001 is not in
your context yet, read that file's exact text, not a summary, before you do anything else, and say
so if you cannot.

---

## 🚀 Start Here

`.agents/` holds only what other repositories and agents use, as `.github/` does for GitHub's
defaults. Anything about this repository itself stays outside it. No agent takes a change from a
branch: it takes the released files, so a word changed here reaches every repository with the next
release. The [README](README.md) says what is here.

---

## 📖 Read First

| Before you change               | Read                                                                                                                                                                                                                   |
| :------------------------------ | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `.agents/AGENTS.md`             | All of it, so that no two rules clash, and [Rules](docs/references/Rules.md) for the reason behind each. Then [Changing The Shared Files](docs/distribution/Changing-The-Shared-Files.md), on how to test and title it |
| `.agents/PROMPTS.md`            | [Writing Prompts](docs/references/Writing-Prompts.md), on what a good prompt holds and how to test one                                                                                                                 |
| A skill in `.agents/skills/`    | All of it, and any [standards](https://github.com/tannergolden/standards) page a section names                                                                                                                         |
| The guard in `.agents/hooks/`   | The text at its top, which says what it blocks and why, and `tests/test_guard.py`                                                                                                                                      |
| The scripts in `.agents/setup/` | The text at the top of each, and [Giving Agents The Rules](docs/distribution/Giving-Agents-The-Rules.md), which tells people how to use them                                                                           |
| The shared check in `.github/`  | [Agent Files](docs/distribution/Agent-Files.md) and [Universal Workflows](https://github.com/tannergolden/standards/blob/HEAD/docs/distribution/Universal-Workflows.md)                                                |
| The README or a page in docs    | [Documentation](docs/README.md), which links the page's standard                                                                                                                                                       |

---

## ✅ Checks

Run these from the root before every push, as the `test` and `lint` jobs of
[Integration](.github/workflows/integration.yml) do:

```bash
python3 -m unittest discover --start-directory tests
ruff check . && ruff format --check .
```

A change is done when both exit 0 and every check on its pull request passes. No command here checks
the documents: Content Checks does that on the pull request.

---

## 📌 Always

- **Change a rule and its row in [Rules](docs/references/Rules.md) in the same commit**, and add
  or drop the row with the rule. A test compares the two lists.
- **Keep a rule's ID for as long as its meaning stays the same.** Give a different rule another ID,
  and never use a dropped one again.
- **Keep the prompt names in WORK-011 the same as the headings** in `.agents/PROMPTS.md`, in the
  same order. An agent finds a prompt by its exact heading, and a test compares them.
- **Leave no blank in a universal prompt**, except in Use A Prompt By Name. Say where the agent
  finds a detail, or have it ask. A prompt only one repository needs goes on that repository's own
  page.
- **Keep each skill under 200 lines**, with the detail left in the standards, and give it steps
  rather than rules. A step that repeats a rule goes stale when the rule changes.
- **Give each thing the guard blocks a test for what it stops and one for what it lets through.** A
  guard that stops ordinary work gets switched off. Add it to the list at the top of the script and
  to the last column of [Rules](docs/references/Rules.md).
- **Keep the guard and `install.py` to Python 3.9 and the standard library**, since macOS carries
  nothing later.
- **Write what is in `.agents/` for every repository.** A fact about one repository belongs in its
  own `AGENTS.md`.
- **Keep `.agents/setup/install.py` where it is, and have it take a release's tag or `remove`.** A
  `setup.sh` that somebody pasted long ago still runs it from the latest release.
- **Keep the path of the guard and the command that runs it.** Codex runs a hook only once its user
  has approved that exact command, and skips a changed one until they approve it again.
- **Change the key in `.agents/setup/setup.sh` in a release that the old key still signs.** Every
  Mac then takes the change by itself, and a pasted copy has to be pasted again.
- **Treat the words of the Universal Rules section as the shared check's own.** It holds every
  repository to them, so a change goes in `agent-files.py`, its page and this file together, and
  breaks each repository that moves its pin.
- **Name this repository's own caller of a shared workflow `.intelligence-<workflow>.yml`**, as
  `.github` does with `.github-`, so nobody takes it for one that other repositories call.
- **List a part in the README in the pull request that adds it**, and never before.

---

## ✋ Ask First

- **Adding, dropping or loosening a universal rule.** Say which failure it answers and how it was
  tested.

---

## 🚫 Never

- **Put a file about this repository in `.agents/`**, which ships to every agent.
- **Add another tool's own instruction file**, such as `CLAUDE.md` or `GEMINI.md`.
- **Copy the universal rules into a repository.** Link to them, so that no copy goes stale.

---

## 🔧 Overrides

These differ from the [standards](https://github.com/tannergolden/standards):

- **Environment & Technologies: no file pins a Python version**, since the jobs run on the runner's
  own Python.
- **Testing Strategy: the tests run in a fixed order**, because Python's own test runner has no
  random one.

---

<div align="center">

**Write it once here, and every repository reads the same words.**

[↑ Back to Top](#top)

</div>
