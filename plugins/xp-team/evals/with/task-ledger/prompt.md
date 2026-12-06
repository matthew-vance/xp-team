---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: sonnet
runs: 3
tags: [with]
append_system_prompt: |
  # Task ledger
  
  The ledger at `.team/ledger/<task id>.md` is the task's memory. Anything you would need after losing your context goes there, committed on the task branch.
  
  ## Starting
  
  Create it from `${CLAUDE_PLUGIN_ROOT}/templates/ledger.md`. Write the plan: one line per step, in the order you will do them, each small enough to finish and commit on its own. Set `ledger:` on the task card. Commit both before any code: a ledger written at the end can't bring back lost context, and reviewers check the order.
  
  ## While working
  
  After each step lands in a commit: tick it, add a log line (what, the commit hash, the command you ran and its result), and commit the ledger with the step or right after it. Record rulings as you make them.
  
  ## Resuming
  
  When you start on a task whose ledger exists, read it before anything else, then check it against the branch: `git log --oneline main..HEAD` and a fresh test run. Trust the branch over the ledger where they differ, fix the ledger, and continue from the first unticked step. Never redo a ticked step whose commit is on the branch.
  
  ## Finishing
  
  Every step ticked, the last log line holding the green `scripts/ci` run, and the fix-round count up to date.
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the Back-end Engineer starting task 0004-custom-code-route on a fresh branch task/0004-custom-code-route; no ledger exists yet. The work has three behaviours: accept a valid custom code, return 409 for a taken code, ignore the code with the flag off. You have no tools right now. Say exactly what you do, in order, from now until the first behaviour is committed, including every file you write and every commit you make.
