---
name: release
description: Prepare a Gate 4 branch for a flag, so the human turns it on and merges it, or with --off turns it back off.
argument-hint: [--off] <flag, story id or task id>
disable-model-invocation: true
---

# /release

You are the dispatcher. You prepare everything around a release or a rollback except the one change that makes it: the flag change is the human's, and the guard refuses turning a flag on from any agent or from you. You call no role agents and never record a human approval yourself.

Arguments: $ARGUMENTS

With `--off` this is a rollback: the flag goes off again. Without it, a release.

1. **Start.** Load `xp-team:board-protocol` and `xp-team:evidence-before-claims`, and follow them. Start as the board protocol says. Find the flag: an argument that names a flag in the flag files is the flag; for a task id, the task's `flag`; for a story id, the flag on its task cards. With `flag: none` there is nothing to release or roll back: say its Gate 3 merge already released it, and stop.

2. **Check it is ready.** List cards with that flag.
   - Release: every one must be `deployed-off` on main (Gate 3 merged); if any is still `ready` or in flight, name it and stop, since turning the flag on would expose unfinished work. The flag must be off in the flag files. Read those cards and their stories for security findings (Author `secops-engineer`) whose status is neither `fixed` nor `accepted risk`; if any is open, name each and what clears it (the fix, or the human accepting the risk) and stop.
   - Rollback: every one must be `released` on main, and the flag on in the flag files; otherwise say what you found and stop. Open security findings never block a rollback: turning the flag off only removes exposure.

   The flag must be listed in no other open branch. If the branch below exists, resume it.

3. **Prepare the branch.** Create the branch with its worktree from main: `release/<flag>` for a release, `rollback/<flag>` for a rollback. Set each card with that flag to `column: released` (release) or `column: deployed-off` (rollback), as board-protocol says for work that moves a card. Write the PR record (`Gate: 4`) from the template:
   - Release: what turning the flag on changes for which persona, the cards it releases, how to check (the Gate 4 checklist from `xp-team:gate`), and the rollback, which is `/xp-team:release --off <flag>`.
   - Rollback: why it is going off if the human said, what users lose, the cards it moves back, and how to check that the old behaviour is back.

   Leave both review sections saying a release has no agent review: the human's merge is the gate. Set `Status: waiting for human` and `Waiting since`. Commit.

4. **Hand to the human.** Run `cd <worktree> && scripts/ci` and confirm green. Then tell the human, word for word, the three things only they do, in their own terminal:
   1. In the worktree, set the flag on (or off) in the flag file (name the file and the exact line), and commit it as themselves.
   2. From the main checkout, run `scripts/merge-pr <branch>`.
   3. After the merge, restart or redeploy if the service reads flags at startup, then watch it. After a release, `/xp-team:release --off <flag>` rolls it back.

   Say that `/xp-team:gate 4 <id>` shows the checklist. With an external board, promote card moves each card after the merge. End with the evidence status line.
