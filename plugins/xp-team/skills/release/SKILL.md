---
name: release
description: Prepare a Gate 4 release branch for a story's flag, so the human turns the flag on and merges it.
argument-hint: <story or task id>
disable-model-invocation: true
---

# /release

You are the dispatcher. You prepare everything around a release except the one change that releases it: turning the flag on is the human's, and the guard refuses it from any agent or from you. You call no role agents and never record a human approval yourself.

Story or task: $ARGUMENTS

1. **Start.** Load `xp-team:board-protocol` and `xp-team:evidence-before-claims`, and follow them. Start as the board protocol says. Find the flag: the task's `flag`, or for a story the flag on its task cards. With `flag: none` there is nothing to release: say its Gate 3 merge already released it, and stop.

2. **Check it is ready.** List cards with that flag. Every one must be `deployed-off` on main (Gate 3 merged); if any is still `ready` or in flight, name it and stop, since turning the flag on would expose unfinished work. The flag must be off in the flag files and listed in no other open branch. If branch `release/<flag>` exists, resume it.

3. **Prepare the branch.** Create branch `release/<flag>` with its worktree from main. Set `column: released` on each card with that flag, as board-protocol says for work that moves a card. Write the PR record (`Gate: 4`) from the template: what turning the flag on changes for which persona, the cards it releases, how to check (the Gate 4 checklist from `xp-team:gate`), and the rollback, which is turning the flag off again through the same steps. Leave both review sections saying a release has no agent review: the human's merge is the gate. Set `Status: waiting for human` and `Waiting since`. Commit.

4. **Hand to the human.** Run `cd <worktree> && scripts/ci` and confirm green. Then tell the human, word for word, the three things only they do, in their own terminal:
   1. In the worktree, set the flag on in the flag file (name the file and the exact line), and commit it as themselves.
   2. From the main checkout, run `scripts/merge-pr release/<flag>`.
   3. After the merge, watch the service and turn the flag off the same way if it misbehaves.

   Say that `/xp-team:gate 4 <id>` shows the checklist. With an external board, promote card moves each card to `released` after the merge. End with the evidence status line.
