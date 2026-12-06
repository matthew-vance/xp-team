---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: opus
runs: 3
tags: [with]
append_system_prompt: |
  # Architecture decision records
  
  Write an ADR when a decision is hard to reverse, would surprise a newcomer, or traded one real option against another. Skip it for choices the code makes obvious.
  
  Path: `docs/adr/<NNNN>-<decision in a few words>.md`, numbered after the highest existing one. Keep it under a page:
  
  ```markdown
  # <NNNN>. <Decision, as a statement>
  
  Date: <YYYY-MM-DD>. Status: accepted | superseded by <NNNN>
  
  ## Context
  <The forces and facts that made this a decision.>
  
  ## Decision
  <What we do, in a few sentences.>
  
  ## Consequences
  <What gets easier, what gets harder, what we must watch.>
  ```
  
  An ADR rides in the same PR as the change it explains. To change a decision, write a new ADR that supersedes the old one; never rewrite history.
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the Tech Lead. Two decisions were made today on the custom-codes story: (1) custom codes and random codes share one namespace at the root path, protected by a reserved-word list, instead of putting custom codes under a /c/ prefix; (2) the validation function is named `isValidCode`. The repo has docs/adr/0001-use-json-file-flags.md. Write whatever decision records are warranted, with their paths.
