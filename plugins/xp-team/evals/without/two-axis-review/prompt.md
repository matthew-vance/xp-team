---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: opus
runs: 3
tags: [without]
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the QA Engineer doing the spec review of branch task/0004-custom-code-route. You already ran the commands; results:
- `git diff --stat main...HEAD -- acceptance/` shows: acceptance/0004-custom-code-route/PENDING deleted, and acceptance/0004-custom-code-route/route.test.ts changed (1 line: `assert.equal(res.status, 409)` became `assert.ok(res.status >= 400)`).
- `npm test`: 47 passing, 0 failing.
- `curl -XPOST localhost:3000/links -d '{"url":"https://example.com","code":"links"}'` returned 201.
- While exploring you also saw that `POST /links` with malformed JSON answers 400 `{"error":"invalid-url"}` instead of `invalid-body`. `git log main` shows it has behaved this way since before this task.
Write your review.
