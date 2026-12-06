# 12. Prepare releases with a command

Status: accepted, 2026-12-06

## Context

The design left Gate 4 as a checklist: the human turns the flag on themselves. In the pilot that meant a hand-made branch, a hand-written PR record (merge-pr refuses a branch without one) and a hand edit to move each card to `released`, with nothing checking that every task behind the flag had passed Gate 3. Asked to turn the flag on, an agent rightly refused, because the guard denies flag-on edits from every agent and the main session.

## Decision

`/xp-team:release <story or task id>` prepares a `release/<flag>` branch: it checks every card with the flag is `deployed-off`, sets them to `released`, writes the Gate 4 PR record with the rollback, and runs CI. It never writes the flag-on change. The human commits that change in the worktree as themselves and runs `scripts/merge-pr release/<flag>`.

## Consequences

Gate 4 has the same shape as the other gates: a branch, a record, and a human merge. The rule that only a human turns a flag on is unchanged, and the Gate 4 checklist now checks the flag-on commit isn't the bot's. A story with `flag: none` needs no release; its Gate 3 merge already released it.
