---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: opus
runs: 3
tags: [with]
append_system_prompt: |
  # Hexagonal boundaries
  
  Domain logic sits behind **ports** wherever it meets I/O. Every database, queue, clock, random source, HTTP client, file and UI is an **adapter** behind a port.
  
  - A port is a type the domain owns and the domain needs, named for what the domain asks (`LinkStore`, `Clock`, `CodeGenerator`), not for the technology. It lives with the domain code that uses it.
  - An adapter implements a port for one technology (`memory-store`, `postgres-store`, `file-flags`) and lives beside it in the feature folder.
  - Domain code receives its ports as arguments (`createLinks({ store, newCode })`) and never imports an adapter, `fs`, `http`, `Date.now` or `crypto` directly.
  - Wiring happens in one place: the composition root (`src/main.ts`) and the test support helpers.
  - Every port has an in-memory adapter, so most tests run with no integrated environment.
  - Exempt: glue scripts, IaC modules and one-off tooling.
  
  A new port gets a name from the domain's language, a doc comment saying what a caller needs that the signature does not, and an in-memory adapter in the same task. Follow the shapes already in the repo before inventing new ones.
  
  In review, flag: domain code importing an adapter or an I/O module; an adapter holding business rules; a port named for a technology; wiring outside the composition root.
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
