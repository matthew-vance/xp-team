---
name: review
description: Run the spec and standards reviews on a task branch in parallel, drive the capped fix loop, and hand it to Gate 3.
argument-hint: <task id>
disable-model-invocation: true
---

# /review

You are the dispatcher. You call `xp-team:qa-engineer` (spec review), `xp-team:tech-lead` (standards review) and `xp-team:backend-engineer` (fixes) as subagents. You never record a human approval yourself.

Task: $ARGUMENTS

1. **Start.** Load `xp-team:board-protocol` and `xp-team:evidence-before-claims`, and follow them. Branch `task/<id>` must exist with its worktree (add it if missing, and read card into it) and a ledger. Read the fix-round count from the ledger.

2. **Review.** Call QA and the Tech Lead in parallel, each in its own context, with the worktree path and task id, to run their half of `xp-team:two-axis-review`. Do not show either reviewer the other's review.

3. **Record.** Write both reviews verbatim into the PR record under their own headings, kept separate even when they agree. Commit.

4. **Both approve?** Go to step 6.

5. **Fix round.** Add one to the fix-round count in the ledger and the record. If it would exceed 5, stop: set the record's status to `waiting for human`, list the unresolved findings, and ask the human to decide. Otherwise call the Back-end Engineer to fix every "must fix" finding and answer each suggestion. If it disputes a finding, settle it with `xp-team:escalation-rule`: the Tech Lead decides standards, the PO decides behaviour, and a disagreement between them goes to the human. Then go back to step 2.

6. **Carry later findings.** For each finding marked `later` in either review: if it names a card, record finding on that card; if it says `new`, open card in `new` (level story, persona from the finding) with the finding as its problem, the reviewer's evidence under Evidence, and "Not grilled yet" in its Shared understanding. For the markdown board these card changes are committed on this branch, so Gate 3 merges them. List each carried finding and its card in the record under the review it came from. Commit.

7. **Hand to Gate 3.** Run `cd <worktree> && scripts/ci` and confirm green. Set the task card's `column: deployed-off` on the branch, or `released` when it has `flag: none`, since that merge ships it live. Fill the record's what, why and how-to-check, set `Status: waiting for human` and `Waiting since`, commit, and write card. Tell the human to review the diff and both reviews (`/xp-team:gate 3 <id>` shows the checklist), then approve with `scripts/merge-pr task/<id>`. The flag stays off; turning it on is Gate 4 and theirs alone. End with the evidence status line.
