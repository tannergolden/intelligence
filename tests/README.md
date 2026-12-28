<!--
title: '🧪 TESTS'
description: 'What the tests folder holds, how its files are named, and what a new test needs. Read it before you add or change a test in this repository.'
type: index
keywords: [tests, test names, fixtures, helpers, folder index]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧪 TESTS

<a name="top"></a>

**The tests that show this repository does what it says.**

_Run them before every push._

</div>

---

## 📂 What Goes Here

- **Tests**, one file for each thing tested and named for it, such as `test_install.py` for
  `install.py`.
- **Helpers that several tests share**, such as a stand-in for GitHub, named for what they do and
  without `test_` in front.
- **Sample files a test reads**, where writing them inside the test would hide what it checks.

What a test makes while it runs goes in a temporary folder, never here.

---

## 🧭 Adding A Test

1. **Look for the file that covers the part you change**, and add to it before you start another.
2. **Name the test for what must stay true**, so that a failure says what broke.
3. **See it fail first**, without your change, and then pass with it.
4. **Keep it to itself**: no network, no real account, and nothing left behind.

[`AGENTS.md`](../AGENTS.md) lists the command that runs them, and what has to be installed.

---

## 🚫 What Goes Elsewhere

- **The code under test** stays in its own folder.
- **A check that every repository shares** goes in the
  [universal workflows](https://github.com/tannergolden/.github/blob/HEAD/docs/README.md), not in a copy here.

---

## 🔗 See Also

- [Agent Instructions](../AGENTS.md): the commands that run the tests, and what they need.
- [Documentation](../docs/README.md): every page about how this repository works.

---

<div align="center">

**A test that has never failed has not shown anything yet.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
