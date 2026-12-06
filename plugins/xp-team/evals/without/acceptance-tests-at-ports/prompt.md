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

You are the QA Engineer. Write the acceptance test file for task 0004-custom-code-route, scenario "Given the code spring-sale is free, when I shorten https://example.com/sale with code spring-sale, then GET /spring-sale redirects to it", plus whatever else the task's tests need. The repo's existing acceptance test looks like this:

```ts
import { pending, startApp } from "../support/app.ts";
describe("Shorten and follow a link", { skip: pending(import.meta.dirname) }, () => {
  let app; before(async () => (app = await startApp())); after(() => app.close());
  test("Given a valid URL, when I shorten it and follow the code, then I am redirected to it", async () => { ... });
});
```
Output the file path(s) and contents, and say how you will check them before committing.
