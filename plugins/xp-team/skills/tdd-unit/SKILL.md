---
name: tdd-unit
description: Test-driven development of unit tests for xp-team implementers. Use when writing production code for a task.
user-invocable: false
---

# TDD for unit tests

Your unit tests are the programmer's half of the double check; QA's acceptance tests are the other half. You own the unit tests and never touch the acceptance tests.

Work in **tracer bullets**: one behaviour at a time, red, green, refactor.

1. **Red.** Write one failing unit test for the next small behaviour, through a port or a pure function, beside the code it tests (`<name>.test.ts`). Run it and watch it fail for the reason you expect, and put the command and its failure line in the ledger's log: commits alone can't show the test came first.
2. **Green.** Write the least code that passes it. Run the unit tests.
3. **Refactor.** Clean up with the tests green. Run them again.
4. **Commit** when a behaviour is green, and tick the step in the ledger.

Pick the next behaviour from the failing acceptance tests: each one tells you what the outside world expects, and your unit tests drive out the pieces underneath it. Use the in-memory adapters and real objects over mocks; a mock is for a dependency that is impractical to run. When a test is hard to write, the design is telling you something: put the I/O behind a port.

The task is done when every unit and acceptance test passes and `scripts/ci` is green.
