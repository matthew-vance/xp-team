---
name: threat-model
description: Lightweight threat modelling per story for the xp-team, kept in docs/security/threat-model.md, with security findings and scenarios that block release until fixed or accepted. Use when refining a card for security, updating the threat model, or deciding whether a security finding blocks release.
user-invocable: false
---

# Threat model

One living file, `docs/security/threat-model.md`, says what the service exposes and what could go wrong with it. Each story that touches an entry point, stored data, a secret or a trust boundary updates it on the card branch, so the human reviews the change at Gate 1 with the story. Create the file the first time, from what the code shows today.

## The file

```markdown
# Threat model

## Entry points
| Entry point | Who can reach it | Input it trusts | Code |
|---|---|---|---|

## Assets
| Asset | Why it matters | Where it lives |
|---|---|---|

## Threats
| # | Threat | Entry point | Impact | Mitigation | Status | Card |
|---|---|---|---|---|---|---|
```

Status is one of `mitigated (<file:line or test>)`, `open`, or `accepted risk: <human> YYYY-MM-DD`. Keep it short: a row per real threat, not a checklist of every category.

## Per story

Walk the story's change through these questions, each against the code it touches:

- **Input**: what new input reaches the service, from whom, and where does it go (a store, a header, a log, a redirect, a shell, a file path, a query)? Probe it: oversized, malformed, control characters, encoded forms, other users' ids.
- **Reach**: can an anonymous caller reach it? Can one user reach what is another's?
- **Abuse**: can a caller make it costly (memory, storage, CPU, a crash that drops state) or use it against third parties (open redirect, phishing, spam)?
- **Disclosure**: does anything secret or personal reach a response, a log line or an error?
- **Secrets and dependencies**: does the change add a secret, a credential or a new dependency?

## Findings

A security finding is a row in the card's Findings table with Author `secops-engineer`, and it blocks release until its Status is `fixed (<commit>)` or `accepted risk: <human> YYYY-MM-DD`. Only the human accepts a risk; record their words, never your own. Because it blocks, raise only what you can show: each finding gives the input, the command and the output that proves it, and its impact in one line. A hunch you cannot show yet is an open question, due by the stage that must settle it.

For each finding and each security open question, propose the Given-When-Then scenario that would settle it, for the PO to take or decline. A scenario costs little even when the threat is unproven: QA's test will show it.

## In the refinement form

Your form's concerns are your security findings. Add these lines after Size reason:

```markdown
- Threats: <the threat model rows this story adds or changes, by #, or "none: <why the story adds no exposure>">
- Security scenarios proposed: <the scenarios, or none>
```

## At release

Before a release or a `flag: none` merge, list every card it ships and their open security findings. Any open one is a stop: name it and what clears it (the fix, or the human accepting the risk). Turning a flag off is never blocked, since it only removes exposure.
