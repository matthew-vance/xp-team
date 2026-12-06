---
name: breakdown
description: Break a Gate-1-approved story into task cards with QA's pending acceptance tests, ending at Gate 2.
argument-hint: <story id>
disable-model-invocation: true
---

# /breakdown

You are the dispatcher. You call `xp-team:tech-lead`, `xp-team:backend-engineer`, `xp-team:qa-engineer` and `xp-team:product-owner` as subagents, one job each, and talk to the human. You never record a human approval yourself.

Story: $ARGUMENTS

1. **Start.** Load `xp-team:board-protocol` and `xp-team:evidence-before-claims`, and follow them. Start as the board protocol says. Check approval must pass for the story (Gate 1); otherwise say what is missing and stop. If branch `qa/<id>` exists, resume it: read its cards and record, and continue from the first step not yet committed. Otherwise create branch `qa/<id>` with its worktree, from `card/<id>` if that branch is unmerged (an external board) or else from main, and read card for the story into it.

2. **Break down.** Call the Tech Lead to break the story into task cards in the worktree with `xp-team:task-breakdown`, and to add the story's flag, off, to the flag file, unless the card qualifies for no flag under `docs/product/product-rules.md`. Give each new `new-<slug>` card its id with open card: rename its file and replace the placeholder id in every card in the worktree. Commit, then write card for each task.

3. **Check the breakdown.** Call the Back-end Engineer, the implementing role, to cross-check each task's size, ports and edges with `xp-team:cross-check`. On disagreement the Tech Lead decides technical points; a scenario change follows `xp-team:escalation-rule`. Record the check on each task card under Findings. Commit.

4. **Acceptance tests.** Call QA to write each task's acceptance tests with `xp-team:acceptance-tests-at-ports`, each task folder holding a `PENDING` file, and to prove each test fails for the expected reason with `PENDING` removed locally. Commit.

5. **Check the tests.** Call the PO and the Tech Lead in parallel, each in its own context, with `xp-team:cross-check`. The PO checks that the tests say what the scenarios mean. The Tech Lead checks the tests' technical choices: the harness and helpers, any change to shared test support, and every place QA departed from the card or flagged a point for the Tech Lead. Any disagreement goes back to QA; the Tech Lead decides technical points, and a scenario in question goes through the escalation rule. Record both checks. Commit fixes.

6. **CI.** Run `cd <worktree> && scripts/ci` and confirm it is green, with the new tests skipped.

7. **Hand to Gate 2.** Fill the PR record (`Gate: 2`): the tasks in pull order with sizes, ports, flag (or the product rule that exempts it) and edges; QA's red-run evidence; the breakdown check and both test checks in place of the two reviews; with an external board, a snapshot of the story and each task. Set `Status: waiting for human` and `Waiting since`. Commit. Tell the human to check the tests say what they mean (`/xp-team:gate 2 <id>` shows the checklist), then approve with `scripts/merge-pr qa/<id>`. After the merge, `/xp-team:pickup` is next. End with the evidence status line.
