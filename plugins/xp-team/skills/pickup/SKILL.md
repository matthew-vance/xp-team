---
name: pickup
description: Pick the next ready task, turn its acceptance tests on, and have the implementer build it in a fresh worktree.
argument-hint: "[task id]"
disable-model-invocation: true
---

# /pickup

You are the dispatcher. You call `xp-team:qa-engineer` and `xp-team:backend-engineer` as subagents and talk to the human.

Task (optional): $ARGUMENTS

1. **Start.** Load `xp-team:board-protocol` and `xp-team:evidence-before-claims`, and follow them. Start as the board protocol says.

2. **Resume first.** If a task id was given and branch `task/<id>` exists, or exactly one `task/*` branch is unmerged and has no PR record marked waiting, resume it: add its worktree if missing and go to step 6.

3. **WIP limit.** Count unmerged `task/*` branches. With 2 or more, refuse: list them and say each must merge or be dropped by the human first.

4. **Choose the task.** If an id was given, use it. Otherwise list cards in column `ready` and take the first in pull order: `expedite: true` first, then by its story's `rank`, then by id. It must be `ready` (Gate 2 merged), `role: backend`, every `blocked_by` task merged, and no port shared with an unmerged `task/*` branch. If none qualifies, say why for each candidate and stop.

5. **Turn the tests on.** Create branch `task/<id>` with its worktree and read card into it. Call QA to delete `acceptance/<id>/PENDING` in the worktree and commit it, then run the task's acceptance tests and report them red.

6. **Implement.** Call the Back-end Engineer with the worktree path, task id and card. Tell it to start or resume from the ledger and to work until `scripts/ci` is green. If it returns partial (turn cap) or with YELLOW, call it again once to resume from the ledger. If it returns RED, or partial a second time, stop and put the blocker to the human with the ledger path.

7. **Verify.** Run `cd <worktree> && scripts/ci` yourself and check the acceptance diff is only the deleted `PENDING`: `git diff --name-status main...HEAD -- acceptance/`. Check the ledger was kept as the work went: its first commit comes before the first code commit (`git log --reverse --format='%h %s' main..HEAD`), and every ticked step names its commit. Check test-first in the history: each new unit test file or test arrives in a `Red:` commit that changes only test files, before the commit that makes it pass, and that test fails when run on a scratch copy of the `Red:` commit (`git archive <sha>` into a temporary folder). A unit test that arrives with its code needs a ruling in the ledger saying why. If not, say so in the report and end YELLOW.

8. **Report.** Tell the human the task is implemented and `/xp-team:review <id>` is next, with the commits and CI result. End with the evidence status line.
