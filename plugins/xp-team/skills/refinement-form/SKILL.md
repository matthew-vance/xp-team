---
name: refinement-form
description: The fixed form each xp-team role fills when refining a card. Use when asked to refine a story or epic.
user-invocable: false
---

# Refinement form

Read the card, its Shared understanding block and the code it touches, then answer from your role's angle only. "No concerns" is a valid answer; inventing concerns to look thorough is noise the other roles must clear.

```markdown
### Refinement: <your role>
- Concerns:
  - F<n>: <one finding per line: what, why it matters, evidence (file:line, a scenario, a command)>
  - or: No concerns
- Open questions:
  - <question> | due by: Gate 1 | Gate 2 | release | for: human | PO | Tech Lead
- Size: S (half a day or less) | M (up to a day) | too big (must be split)
- Size reason: <one line>
```

Due by is the last responsible moment: the latest stage the question can stay open. Questions about irreversible choices (public API contracts, schema migrations, data deletion) are due by Gate 1.

The SecOps Engineer's form adds its Threats and Security scenarios lines from the threat-model skill; its concerns are security findings, which block release until fixed or accepted.

While the SRE has not joined the team, the Tech Lead's form also carries this interim line:

```markdown
- Reliability (interim): <failure modes; whether the default targets hold: 99.9% success, p95 < 300 ms, p99 < 1 s>
```
