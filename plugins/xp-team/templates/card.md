---
id: <number>-<slug>
level: <epic | story | task>
parent: <parent card id, or none>
persona: <a persona from docs/product/personas.md>
column: <new | approved | ready | deployed-off | released>
rank: <PO's order, lower first; tasks inherit their story's>
expedite: false
size: <S | M | too-big>
loops: 0
role: <backend; tasks only>
flag: <flag name; tasks only>
ports: [<ports and adapters touched; tasks only>]
blocked_by: [<task ids; tasks only>]
ledger: <.team/ledger/<id>.md once work starts; tasks only>
understanding_confirmed: <"<human> YYYY-MM-DD", or empty until they confirm>
---

# <Title>

As a <persona>, I want <capability>, so that <outcome>.

## Shared understanding

- Problem:
- Persona:
- Outcome:
- In scope:
- Out of scope:
- Terms:

## Scenarios

```gherkin
Scenario: <name>
  Given <context>
  When <action>
  Then <observable result>
```

## Open questions

| # | Question | Due by | Answer |
|---|---|---|---|

Due by is one of: Gate 1, Gate 2, release.

## Refinement

Depth: <light | full>, because <reason>

<One refinement form per role, as each role wrote it.>

## Findings

| # | Author | Finding | Checked by | Verdict | Status |
|---|---|---|---|---|---|

Status is open until the checking role has agreed or disagreed.

## Evidence

<Commands run and their results, newest first.>
