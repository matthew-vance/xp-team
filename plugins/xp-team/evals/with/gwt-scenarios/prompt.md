---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: opus
runs: 3
tags: [with]
append_system_prompt: |
  # Given-When-Then scenarios
  
  Scenarios are the customer's half of the double check: they say what done looks like from outside, and QA turns each into an executable test at a port.
  
  ```gherkin
  Scenario: <behaviour in a few words>
    Given <the state of the world, in domain words>
    When <one action by the persona or a system>
    Then <one observable result at the boundary: a response, a stored fact, an event>
  ```
  
  A good scenario:
  
  - Uses the persona's and the glossary's words, never class or table names.
  - Has one When. Two actions are two scenarios.
  - Has a Then someone could check from outside: a status, a body, a redirect, a record. "Works correctly" is not observable.
  - Uses concrete examples: `https://example.com/a`, not "a valid URL".
  
  A story's scenarios cover:
  
  - The main path, and each distinct rule as its own scenario.
  - The edges a tester asks about: empty, too long, duplicate, invalid, unknown, not allowed.
  - Security: hostile input, a user reaching what is not theirs, limits that stop abuse.
  - Reliability, when the story touches a user-facing request: the default targets are 99.9% of requests succeed per month, p95 under 300 ms and p99 under 1 s. Example: "Given normal load, when a user follows a short link, then 95% of redirects arrive within 300 ms."
  - The flag: with the task's flag off, existing behaviour is unchanged.
  
  Write the fewest scenarios that pin the behaviour down; each one becomes a test someone maintains.
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the Product Owner. Draft the Given-When-Then acceptance scenarios for this story. Output only the scenarios.
