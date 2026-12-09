---
name: gate
description: Show the Gate 1, 2, 3 or 4 checklist for a card with the evidence filled in, and the exact command that approves it.
argument-hint: <1|2|3|4> <card id>
disable-model-invocation: true
---

# /gate

Read only: change no file, commit nothing, call no agent. Gate and card: $ARGUMENTS

Load `xp-team:board-protocol` and its adapter. Find the gate's branch and PR record (Gate 1 `card/<id>`, Gate 2 `qa/<story id>`, Gate 3 `task/<id>`, Gate 4 `release/<flag>` or `rollback/<flag>`) and read the record and diff from that branch with `git show` and `git diff main...<branch>`. Read the card from the branch with the markdown board; with an external board, check the gate against the record's Card snapshot and say if read card now differs from it. Check each item yourself and mark it ✓ with its evidence (a file and line, a command and its output) or ✗ with what is missing. Run `scripts/ci` in the branch's worktree for Gates 2, 3 and 4.

**Gate 1, definition review (story):** right problem, and a persona defined in `docs/product/personas.md`; Shared understanding confirmed by the human; scenarios complete in Given-When-Then, with security, reliability and flag-off cases, or the human's recorded decision for a missing security or reliability case (✓ with that decision as evidence); SecOps's Threats line, and `docs/security/threat-model.md` updated on the branch if the story adds exposure; interim reliability note; size credible and agreed; open questions due by Gate 1 answered; every finding checked by a second role.

**Gate 2, expectation check (tasks):** each task half a day to a day; ports and adapters listed; flag named and defined off, or `flag: none` with the card qualifying under `docs/product/product-rules.md`; scope boundaries clear; acceptance tests say what the scenarios mean, each shown red with `PENDING` removed; `PENDING` in every task folder; CI green; PO's and Tech Lead's checks of the tests recorded; no port overlap with in-progress tasks.

**Gate 3, code review (task):** behaviour matches the task; acceptance tests unchanged except the deleted `PENDING`; unit tests meaningful, not just green; hexagonal boundaries kept; spec, standards and security reviews all approve; with `flag: none`, since the merge releases it, no open security finding on the task or its story (each `fixed` or `accepted risk` by the human); rulings reasonable; ledger kept as the work went (first commit before the code, each step naming its commit) and complete; API docs updated; CI green; flag still off (with `flag: none`, merging releases the fix at once: say so).

**Gate 4, release (`release/<flag>`):** every card with the flag `deployed-off` on main and set to `released` on the branch; no open security finding on those cards or their stories; the flag-on change is the only flag change, and its commit is the human's, not `xp-team-bot`'s; CI green; monitoring healthy; who gets it first; rollback plan (`/xp-team:release --off <flag>`). For a `rollback/<flag>` branch: every card with the flag `released` on main and set back to `deployed-off` on the branch; the flag-off change is the only flag change, and its commit is the human's; CI green; how to check the old behaviour is back. Before the branch exists, show the checklist and say `/xp-team:release <id>` prepares it.

End with the action that approves the gate, word for word: for Gate 1, the action check approval names; for Gates 2, 3 and 4, `scripts/merge-pr <branch>`, run by the human from the main checkout in their own terminal. Say plainly if any item is ✗, and that approving is their call.
