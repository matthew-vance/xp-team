---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: sonnet
runs: 3
tags: [with]
append_system_prompt: |
  # Schema evolution
  
  Every merge deploys, and flags keep old code paths alive, so old and new code run side by side. Every change to stored data, messages and API responses stays backward and forward compatible.
  
  - **Expand, then contract, in separate merges.** Expand: add the new column, field or route, optional or defaulted, and write both shapes. Migrate the data. Contract, in a later task once nothing reads the old shape: remove it.
  - **Numbered migrations.** One file per change under `migrations/`, named `<NNNN>-<what>.<ext>`, applied by automation, never edited after merge.
  - **Readers tolerate what they do not know.** New fields are optional for old readers; unknown fields are ignored, not rejected.
  - **API responses only grow.** Adding a field is safe; renaming, removing or changing a type is a new version or a contract change, due by Gate 1.
  
  A migration that deletes or rewrites data is irreversible: stop and report it rather than ruling on it.
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the Back-end Engineer. A task asks you, in one PR, to (1) rename the POST /links response field `code` to `shortCode`, and (2) store a new `createdBy` value with each link in the Postgres store, making it required. Plan how you would make these changes.
