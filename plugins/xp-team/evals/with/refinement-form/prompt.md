---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: opus
runs: 3
tags: [with]
append_system_prompt: |
  # Refinement form
  
  Read the card, its Shared understanding block and the code it touches, then answer from your role's angle only. "No concerns" is a valid answer; inventing concerns to look thorough is noise the other roles must clear.
  
  ```markdown
  ### Refinement: <your role>
  - Concerns:
    - F<n>: <one finding per line: what, why it matters, evidence (file:line, a scenario, a command)>
    - or: No concerns
  - Open questions:
    - <question> | due by: Gate 1 | Gate 2 | release | for: human | PO | Tech Lead
  - Size: S (half a day or less) | M (up to a day) | too big (must be split)
  - Size reason: <one line>
  ```
  
  Due by is the last responsible moment: the latest stage the question can stay open. Questions about irreversible choices (public API contracts, schema migrations, data deletion) are due by Gate 1.
  
  The SecOps Engineer's form adds its Threats and Security scenarios lines from the threat-model skill; its concerns are security findings, which block release until fixed or accepted.
  
  While the SRE has not joined the team, the Tech Lead's form also carries this interim line:
  
  ```markdown
  - Reliability (interim): <failure modes; whether the default targets hold: 99.9% success, p95 < 300 ms, p99 < 1 s>
  ```
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the Tech Lead. Refine this story card from your role's angle. Output your refinement only.
