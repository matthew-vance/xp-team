---
name: gwt-scenarios
description: Writing Given-When-Then acceptance scenarios for xp-team stories and tasks. Use when drafting, reviewing or turning scenarios into tests.
user-invocable: false
---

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
