# 9. Add a breakdown command

Status: accepted, 2026-12-05

## Context

The design ran breakdown and acceptance tests between Gate 1 and Gate 2 but gave no command to start them; /refine stopped at Gate 1 and /pickup assumed ready tasks.

## Decision

`/xp-team:breakdown <story id>` has the Tech Lead break the story into tasks, the Back-end Engineer check sizes and slices, QA write pending acceptance tests and show them red, and the PO check they match the intent. It ends at Gate 2 on a `qa/<story id>` branch.

## Consequences

There are ten commands, and every step between gates has one. The Back-end Engineer preloads task-breakdown so its check knows the vertical-slice rule.
