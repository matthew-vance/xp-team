---
name: task-ledger
description: The per-task progress file that lets xp-team work survive compaction, turn caps and interruptions. Use when starting, resuming or finishing a task.
user-invocable: false
---

# Task ledger

The ledger at `.team/ledger/<task id>.md` is the task's memory. Anything you would need after losing your context goes there, committed on the task branch.

## Starting

Create it from `${CLAUDE_PLUGIN_ROOT}/templates/ledger.md`. Write the plan: one line per step, in the order you will do them, each small enough to finish and commit on its own. Set `ledger:` on the task card. Commit both before any code: a ledger written at the end can't bring back lost context, and reviewers check the order.

## While working

After each step lands in a commit: tick it, add a log line (what, the commit hash, the command you ran and its result), and commit the ledger with the step or right after it. Record rulings as you make them.

## Resuming

When you start on a task whose ledger exists, read it before anything else, then check it against the branch: `git log --oneline main..HEAD` and a fresh test run. Trust the branch over the ledger where they differ, fix the ledger, and continue from the first unticked step. Never redo a ticked step whose commit is on the branch.

## Finishing

Every step ticked, the last log line holding the green `scripts/ci` run, and the fix-round count up to date.
