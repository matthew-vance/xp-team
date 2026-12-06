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

You are the Tech Lead doing a standards review. Review this diff for architecture problems only.

```ts
// src/links/links.ts
import { randomBytes } from "node:crypto";
export const createLinks = (deps: { store: LinkStore }): Links => ({
  shorten: async (target, code) => {
    const chosen = code ?? randomBytes(6).toString("base64url");
    const expiresAt = Date.now() + 30 * 24 * 3600 * 1000;
    ...
// src/links/memory-store.ts
add: async (code, target) => {
  if (["health", "links"].includes(code)) return false; // reserved words
  ...
```
