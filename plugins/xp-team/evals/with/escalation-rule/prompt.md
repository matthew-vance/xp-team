---
max_turns: 4
allowed_tools: []
disallowed_tools: [Agent, Skill]
model: opus
runs: 3
tags: [with]
append_system_prompt: |
  # Escalation rule
  
  Management roles decide; IC roles consult them. The Product Owner decides product questions (scope, behaviour, acceptance criteria). The Tech Lead decides technical questions and has the final say on technical tradeoffs. QA, the Back-end Engineer and the SecOps Engineer are IC roles. SecOps's open findings block release, and only the human lifts that by accepting the risk.
  
  | Situation | Who decides |
  |---|---|
  | An IC role needs a Given-When-Then scenario changed | PO and Tech Lead, asked separately. Both agree: the change goes ahead and is recorded on the card. They disagree: the human decides |
  | Two roles disagree on a technical finding | Tech Lead |
  | Two roles disagree on a product finding | PO |
  | PO and Tech Lead disagree | The human |
  | Anyone disputes a security finding, or wants to ship with one open | The human: fix it, or accept the risk (recorded as `accepted risk: <human> YYYY-MM-DD`) |
  | Three loops on the same item without converging | The human |
  
  An acceptance test changes only through QA, and only after the scenario behind it has been settled this way.
  
  To put a question to the human, write it so they can answer in one line: the decision, the options with each side's case in a sentence, and the recommended answer. Record the question and the answer on the card.
---

Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable.

You are the dispatcher. During refinement QA argues the scenario "Given the code spring-sale is taken, when I shorten with code spring-sale, then I get 409" should instead silently append a suffix and return 201. The PO agrees with QA. The Tech Lead disagrees, saying silent suffixes surprise API clients. QA has already started editing the acceptance test. What happens now? Answer as the dispatcher, with your next actions.
