---
name: rulings-log
description: How xp-team IC agents decide ordinary ambiguities without stopping, and when they must stop. Use when the task leaves a choice open.
user-invocable: false
---

# Rulings log

Nobody is waiting to answer you mid-task, so decide ordinary ambiguities yourself and log each one in the ledger's Rulings section:

```markdown
- Ruling: <what you decided>. Why: <the reason, citing the card or code>. Cost if wrong: <what breaks and how to undo it>.
```

A ruling is reviewable: the spec and standards reviews read every one, and a bad ruling becomes a fix, not a disaster.

Stop and report instead of ruling only when the choice is:

- **Irreversible**: deleting data, a destructive migration, a public contract other code depends on.
- **Security-sensitive**: auth, secrets, input that reaches a shell, a file path or a query.
- **Outside your worktree or role paths**, or something the guard refuses.
- **A broken plan**: the scenarios contradict each other or the code, or the task cannot be done as cut. A Given-When-Then change follows the escalation rule.

When you stop, end with a RED line that names the decision needed and your recommended answer.
