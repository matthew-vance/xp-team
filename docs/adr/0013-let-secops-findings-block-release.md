# 13. Let SecOps findings block release

Status: accepted, 2026-12-09

## Context

In pilot 1 the Tech Lead's interim security notes found the two remote crashes, the log leaks and the unhandled rejection behind four of the six stories. That depended on one role remembering to look, with no threat model behind it, and nothing checked security at review or at release.

## Decision

A `secops-engineer` agent joins the team, read-only on code, with a `threat-model` skill. It fills its own refinement form (light refines too), keeps one living threat model in `docs/security/threat-model.md` that changes on the card branch and is reviewed at Gate 1, and runs a third independent review at `/review`.

A security finding is a Findings row with Author `secops-engineer`. It blocks Gate 4, and Gate 3 for a `flag: none` fix, until it is `fixed (<commit>)` or `accepted risk: <human> YYYY-MM-DD`. Only the human accepts a risk, so a disputed finding escalates to them. Rollbacks are never blocked.

The guard denies writes from any plugin role missing from `role_paths`, so a role that joins later is not unrestricted in a repo set up before it.

## Consequences

Every story pays for one more form and one more review. In exchange, security is owned, and shipping with a known hole takes a recorded human decision. The block is held by `/release` and the gate checklists, with the human's merge as the real gate: no hook can read a finding's status. Threat models are per story, not per epic, until epics exist. Security CI config waits until there is a scanner worth wiring up. Reliability stays interim with the Tech Lead until the SRE joins.
