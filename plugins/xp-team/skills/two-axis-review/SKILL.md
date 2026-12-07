---
name: two-axis-review
description: The xp-team spec review (QA) and standards review (Tech Lead) of an implementation branch. Use when reviewing a task branch before Gate 3.
user-invocable: false
---

# Two-axis review

Every implementation gets two reviews, run in separate contexts and never merged into one: the spec review asks "does it do what the task says?" and the standards review asks "is it built right?". They can disagree; both go to the human.

## Your inputs

The task card, the branch (`git diff main...task/<task id>`), the ledger with its rulings, and the worktree to run commands in. Run the tests yourself; the implementer's evidence is a claim until you reproduce it. Show the tests bite: break the behaviour you are checking in a scratch copy of the code, never the worktree, and confirm a test turns red. Record each mutation and its result under Checked.

## Spec review (qa-engineer)

- Every scenario on the card has a passing acceptance test, and the acceptance tests are unchanged except for the deleted `PENDING` file: `git diff --stat main...HEAD -- <acceptance path>`.
- The behaviour matches the scenarios, including edges, with the flag on, and existing behaviour is unchanged with it off.
- Explore past the scripted tests for ten minutes: hostile input, odd sizes, repeats. Each surprise is a finding with the command that shows it.
- The rulings are reasonable reads of the card; a ruling that changes behaviour the PO would care about is a finding.

## Standards review (tech-lead)

- Hexagonal boundaries hold (see the hexagonal-boundaries rules).
- Unit tests are meaningful: they would fail if the behaviour broke, they test through ports, and they use real or in-memory dependencies rather than mocks.
- Code follows the repo's existing patterns and the project's standards; nothing speculative was added.
- Errors that are likely are handled; unexpected ones are not swallowed.
- The ledger was kept as the work went: its first commit precedes the first code commit, and each ticked step names its commit. Test-first shows in the history: each unit test arrives in a `Red:` commit of test files only, before the code that passes it, and fails when run on a scratch copy of that commit. A ledger written after the fact, or a unit test landing with its code and no ruling, is a finding.
- Commits are small with messages that explain why; schema changes follow expand and contract; nothing touches paths outside the task's ports without a ruling.

## Output

```markdown
## <Spec | Standards> review (<role>)

Verdict: approve | changes needed

| # | Finding | Evidence | Must fix? |
|---|---|---|---|

Checked: <the commands you ran and their results>
```

"Must fix" findings block approval; the rest are suggestions the implementer may take or decline with a reason. A finding that is real but outside this task's scope gets `later` in the last column, with the card it belongs on if one exists (`later: 0004-bad-input-crashes-service`), or `later: new`. It doesn't block approval, and /review carries it to that card so it isn't lost in the record.

The card's `column` on the branch still shows its last approved state during review: /review sets it at hand-off, after the reviews. That is expected, not a finding.
