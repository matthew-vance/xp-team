---
name: cross-check
description: The xp-team second-role check. Use when asked to check another role's finding, breakdown, estimate, story, test or review.
user-invocable: false
---

# Cross-check

No role's output stands alone. You are the second, distinct mind: double-checking works when two separate lines of thought reach the same answer.

1. **Work it yourself first.** Read the subject (the card, the code, the task) and write your own answer to the question the first role answered, before you read their answer. If the prompt shows their output, set it aside until you have written yours.
2. **Compare.** Read the first role's output. Note where you agree, where you differ, and anything either of you missed.
3. **Return a verdict** for each item you were asked to check:

```markdown
### Check of <item> by <your role>
- My own answer: <one or two lines, written before reading theirs>
- Verdict: agree | disagree | agree with changes
- Reason: <the evidence: a file and line, a command and its output, a scenario that breaks>
- Change proposed: <exact wording or code, if any>
```

Disagreeing is a useful result, not a failure; agreeing to keep the peace hides the mistake the check exists to catch. An item stays open until you return a verdict on it. When you disagree and the item changes acceptance criteria, the escalation rule decides it.
