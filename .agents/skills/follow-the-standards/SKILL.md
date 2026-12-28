---
name: follow-the-standards
description: >-
  Gives the owner's steps for opening a pull request, fixing a failing check, resolving a merge
  conflict, promoting a branch, releasing a version, making a hotfix, planning a change, fixing a
  bug, reviewing or auditing work, and researching a question. Use before starting any of these,
  however short the request is, and also when the user only asks how to go about one, reports that
  something is broken or red, or wants the text for a merge.
---

# Follow The Standards

Find the section for the job, and follow its steps in order. A job can need two sections, such as a
hotfix and then a release.

- **The rules still apply.** These steps add to the universal rules and never lift one. A step that
  pushes, opens or publishes still needs your user to have asked for it.
- **The standards hold the detail.** Each section names its pages by their path in the `docs/`
  folder of [the standards](https://github.com/tannergolden/standards). Read the part that covers
  the job, not the whole page. Where the two differ, the standards win.
- **A repository can differ.** Its own `AGENTS.md` and `docs/` win over both.
- **This skill's source** is `.agents/skills/follow-the-standards/SKILL.md` in
  [intelligence](https://github.com/tannergolden/intelligence). Propose a change there, never in an
  installed copy.

## Open A Pull Request

Pages: `distribution/Pull-Requests-&-Code-Reviews.md`, `distribution/Conventional-Commits.md`.

1. Fetch, and check that the branch starts from the tip of the branch it merges into. Rebase it if
   not.
2. Search the open and merged pull requests for the same work. Update an open one that has the same
   goal, and stop if a merged one already did it. Wait for an open one that only shares files.
3. Read the whole diff as a stranger would. Take out anything the goal does not need.
4. Run the documented checks on the last commit, and keep each result for the description.
5. Fill in the repository's template. Give the reason first, then what changed, then what you ran
   and on which commit, then what nobody checked.
6. Push, open it into the default branch, and compare the title, base and commit on GitHub with
   yours. A hotfix goes into `Release`, and a spike into `Experimental`.
7. Where a medium or large change needs it, or your user asks, open it as a draft and review it as
   "An Agent's Self-Review" on the first page says. Your user approves the text before you post it.
8. Watch its checks to the end. Leave the merge to your user.

## Fix A Failing Check

Pages: `distribution/Continuous-Integration-&-Delivery.md`, `distribution/Universal-Workflows.md`.

1. Read the log of the failing job itself, not the summary. Note the first error, not the last.
2. Check whether the same job fails on the base branch. If it does, say so before you change
   anything.
3. Run the same check locally, and see it fail the same way.
4. Fix the cause on the pull request's own branch, never in a second pull request. Two cases differ:
   - **A promotion has no branch of its own.** Correct its title or description there. Anything else
     takes a topic pull request into the branch it promotes.
   - **On a long-lived branch**, this comes before any other work. Propose a revert when a fix takes
     longer than about ten minutes.
5. Run the check again, see it pass, and push. Then correct any result the description now gets
   wrong.
6. Rerun a job only when its log shows a fault outside the change, such as a network error, and only
   once.

## Resolve Merge Conflicts

Pages: `distribution/Branching-Strategy-&-Workflow.md`, `references/Git-Commands.md`.

1. Fetch, and list what merged into the base since the branch left it.
2. Rebase the topic branch onto the base. Merge the base into it instead when:
   - anyone else has built on the branch, or the rules bar you from force-pushing it
   - it is a back-merge, since a rebase drops the merge it exists to carry
3. For each conflict, read both sides' commits and keep what each one meant to do. Never take one
   side whole without reading the other.
4. Search for conflict markers, then compare the branch's diff with the one before. Only the
   resolved lines may differ.
5. Run the checks again. Check that each rewritten commit kept its author, sign-off and signature.
6. Push, with `--force-with-lease` after a rebase.

## Promote A Branch

Pages: `distribution/Branching-Strategy-&-Workflow.md`, `distribution/Releases-&-Versioning.md`.

1. Check the path: `Development` into `Preview`, or `Preview` into `Release`. `Experimental` goes
   into `Development` once, as development starts. No promotion skips a tier.
2. Check that it is worth it: significant changes since the last one, or a candidate that passed
   validation. A security fix, or a fix for a defect on `Preview` or `Release`, may go alone.
3. Check that no other promotion into that tier is open, and that the lower tier's checks pass.
   Never promote straight after another promotion: after the one from `Experimental`, `Development`
   first takes changes of its own. Only `Preview` goes up without any, once its candidate passes.
4. Title it `chore(promotion): <emoji> promote <tier> to <tier above>`. List what it brings by pull
   request number. Into `Release`, add the release checklist.
5. Give your user the merge commit's description to paste: what the merge brings, why now, what
   follows, then the trailers.
6. Remind them to choose **Create a merge commit**, never a squash.

## Release A Version

Pages: `distribution/Releases-&-Versioning.md`, `distribution/Continuous-Integration-&-Delivery.md`.

1. Work out the version from the changes since the last tag: a break is a MAJOR, a feature a MINOR,
   and any other change to what ships a PATCH. The largest wins. Your user confirms it. Where the
   build reads a version from a file, a pull request sets it there first.
2. Promote `Development` into `Preview`. Your user tags that merge commit `v<version>-rc.<n>` and
   publishes it as a pre-release.
3. Validate the candidate where it will really run, for as long as the README says. A problem means
   a fix and a new candidate.
4. Promote `Preview` into `Release`.
5. Give your user the commands that sign the tag on the merge commit and push that one tag. Never
   push with `--tags`.
6. Check that the release workflow passed, and that the draft has every file and names every change.
7. Write the summary for the draft: what changed for the reader, whether to upgrade, and what they
   must do. Your user publishes it.

A released tag never moves. A wrong release is answered with the next version.

## Make A Hotfix

Pages: `distribution/Branching-Strategy-&-Workflow.md`, `distribution/Releases-&-Versioning.md`.

1. Check that the defect is on `Release` and cannot wait for a promotion. Anything else is a normal
   fix on the default branch.
2. Cut `hotfix/<topic>` from `Release`. Make the smallest change that fixes it, with a test that
   fails without it.
3. Open its pull request into `Release`. It lands as a squash.
4. Release it as the next PATCH that no tag has used, candidates included. It needs no candidate of
   its own.
5. At once, cut `chore/back-merge-<x>-<y>-<z>` from `Development`, and merge `Release` into it.
6. Open its pull request into `Development`. It lands as a merge commit, before anything else is
   promoted.

## Plan A Change

Pages: `technical/Design-&-Architecture-Decisions.md`,
`distribution/Pull-Requests-&-Code-Reviews.md`.

1. Read the code and docs the change touches, and the decisions already made about them.
2. Ask only what the repository cannot answer and what would change the plan.
3. Write the result wanted, the steps in order, the files each one touches, how each is proven, and
   what could go wrong.
4. Split it into pull requests of one goal each, in an order where each works on its own.
5. Say what is left out, and recommend one way where there is a choice.
6. Show the plan, and wait for a go-ahead before you change anything.

## Fix A Bug

Pages: `distribution/Testing-Strategy.md`, `technical/Error-Handling.md`.

1. Reproduce it first. If you cannot, say what you tried and what you need.
2. Check the history, in case it is already fixed or half fixed.
3. Follow it back to the cause, and prove the cause before you change anything.
4. Write a test that fails because of it, where the repository has tests.
5. Fix the cause with the smallest change. Look for the same mistake elsewhere, and report what you
   find.
6. Run the reproduction, the new test and the checks that cover it.

## Review A Change

Pages: `distribution/Pull-Requests-&-Code-Reviews.md`, `operations/Security-&-Secrets.md`.

1. Settle the scope: one change, or everything there is. Change nothing while you review.
2. List every file in scope, and read each one whole. Keep a list of any you did not read.
3. Compare each claim in the description, docs and comments with what the files do.
4. Prove each finding with a file, a line and a case that goes wrong. Drop what you cannot prove, or
   mark it as a question.
5. Rank the findings by the harm they do, and never invent one to fill the list. Finding nothing is
   a valid result.
6. Report the verdict first, then the findings, then what you did not check.

## Research A Question

Page: `introduction/Artificial-Intelligence.md`. Where a repository has it,
`docs/research/README.md` sets the layout.

1. Write down the question and what the answer will decide.
2. Look for a report that fits in `docs/research/`, as rule RES-001 says.
3. Open the primary source for each claim: a specification, vendor documentation, a paper or the
   code itself. A search result's summary is not a source.
4. Look for evidence against the answer you expect.
5. Test what you can in a small trial, and say how small it was.
6. Save the report as that rule says, with the answer first and what stays unknown last.
