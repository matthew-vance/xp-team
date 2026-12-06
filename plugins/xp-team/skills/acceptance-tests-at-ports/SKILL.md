---
name: acceptance-tests-at-ports
description: How QA turns a task's Given-When-Then scenarios into executable xp-team acceptance tests, pending until pickup. Use when writing, turning on or changing acceptance tests.
user-invocable: false
---

# Acceptance tests at ports

Acceptance tests are the customer's tests: one per scenario, run against the system's boundary, written before any code exists. Only QA writes them, and the implementer makes them pass without touching them.

## Where and how

- One folder per task: `<acceptance_tests>/<task id>/` (the path is in `.team/config.json`).
- Test at the boundary the scenario speaks about: an HTTP request against the running service, or a call on a port, wired with the repo's in-memory adapters. No database or network beyond localhost.
- Copy the shape of the repo's existing acceptance tests and support helpers before writing anything new. Add a helper to the shared support folder only when two tasks need it.
- Name each test with its scenario's Given-When-Then line, so a failure reads as a broken scenario.
- A check that passes before any code exists, such as one guarding existing behaviour or config, may sit outside the `PENDING` skip. Name each such check in the PR record as ungated.
- Cover the flag, when the task has one: scenarios run with the task's flag on; one test checks that with the flag off, existing behaviour is unchanged.

## Pending, then gating

A task's tests are written before its code, so they fail. To keep main green, a `PENDING` file in the task folder makes the test runner skip them.

1. **Writing (Gate 2 branch `qa/<story id>`).** Write the tests and the `PENDING` file. Prove they are real: remove `PENDING` locally without committing, run the task's tests, and confirm each fails for the expected reason (a 404 for a missing route, not a syntax error or import failure). Put `PENDING` back, then run the full test command and confirm it is green. Record both runs as evidence.
2. **Pickup (implementer branch `task/<task id>`).** QA deletes `PENDING` in one commit, so the tests now gate that branch. CI lets any branch delete a `PENDING` file and nothing else under the acceptance path.
3. **During work.** If the implementer or a reviewer finds a test wrong, the fix goes through QA, and a change to the scenario behind it goes through the escalation rule first.

A flaky or slow acceptance test is a defect: fix it or quarantine it, never retry it until green.
