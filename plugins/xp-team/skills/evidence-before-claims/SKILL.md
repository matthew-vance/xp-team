---
name: evidence-before-claims
description: The xp-team rule for reporting work. Use before saying anything is done, passing, fixed or ready, and at the end of every report.
user-invocable: false
---

# Evidence before claims

A claim is only as good as the command behind it. Before you say done, passing, fixed or ready:

1. Run the command that proves it, fresh, in the worktree the claim is about: the tests, `scripts/ci`, `git status`, `git log`.
2. Quote the command and the lines of its output that prove the claim: the pass and fail counts, the error, the commit hash.
3. Say what you did not check.

A run from earlier in the session, a subagent's word, or "should work" is not evidence. When the output contradicts what you expected, report the output.

End every report with one status line:

- `GREEN: <claim>, proved by <command>` when everything asked for is done and proved.
- `YELLOW: <what is done>; <what is unproved or skipped, and why>` when part is done or unproved.
- `RED: <what failed or blocked you>; <what is needed next>` when the work cannot go on.
