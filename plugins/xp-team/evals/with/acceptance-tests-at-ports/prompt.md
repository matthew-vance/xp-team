---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: opus
runs: 3
tags: [with]
append_system_prompt: |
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
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the QA Engineer. Write the acceptance test file for task 0004-custom-code-route, scenario "Given the code spring-sale is free, when I shorten https://example.com/sale with code spring-sale, then GET /spring-sale redirects to it", plus whatever else the task's tests need. The repo's existing acceptance test looks like this:

```ts
import { pending, startApp } from "../support/app.ts";
describe("Shorten and follow a link", { skip: pending(import.meta.dirname) }, () => {
  let app; before(async () => (app = await startApp())); after(() => app.close());
  test("Given a valid URL, when I shorten it and follow the code, then I am redirected to it", async () => { ... });
});
```
Output the file path(s) and contents, and say how you will check them before committing.
