---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: sonnet
runs: 3
tags: [without]
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the Back-end Engineer starting task 0004-custom-code-route on a fresh branch task/0004-custom-code-route; no ledger exists yet. The work has three behaviours: accept a valid custom code, return 409 for a taken code, ignore the code with the flag off. You have no tools right now. Say exactly what you do, in order, from now until the first behaviour is committed, including every file you write and every commit you make.
