---
name: adr
description: When and how to write an xp-team architecture decision record. Use when a technical choice is hard to reverse, surprising, or a real tradeoff.
user-invocable: false
---

# Architecture decision records

Write an ADR when a decision is hard to reverse, would surprise a newcomer, or traded one real option against another. Skip it for choices the code makes obvious.

Path: `docs/adr/<NNNN>-<decision in a few words>.md`, numbered after the highest existing one. Keep it under a page:

```markdown
# <NNNN>. <Decision, as a statement>

Date: <YYYY-MM-DD>. Status: accepted | superseded by <NNNN>

## Context
<The forces and facts that made this a decision.>

## Decision
<What we do, in a few sentences.>

## Consequences
<What gets easier, what gets harder, what we must watch.>
```

An ADR rides in the same PR as the change it explains. To change a decision, write a new ADR that supersedes the old one; never rewrite history.
