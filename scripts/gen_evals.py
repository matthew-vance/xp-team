"""Writes the with/without eval cases for the xp-team practice skills.

Usage: gen_evals.py <evals dir> <skills dir> [case,case...]
The "with" arm appends the skill body to the system prompt, because
preloaded skills never go through the Skill tool, so plugin eval's own
ablation can't remove them. Run `just evals-gen` after changing a skill."""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])

REPO = """Context: the repo is a TypeScript link-shortener service in an xp-team project (role agents, Gates 1-4, local PRs, flags in flags/flags.json, acceptance tests under acceptance/<task id>/).
Code today: src/links/links.ts has `createLinks({ store, newCode })` with `shorten(target)` and `resolve(code)`; the `LinkStore` port (`get`, `add` returning false on collision) has an in-memory adapter in src/links/memory-store.ts. src/http/server.ts serves `GET /health`, `POST /links {"url"}` -> 201 `{"code"}` or 400 `{"error":"invalid-url"}`, and `GET /<code>` -> 302 or 404. Wiring is in src/main.ts. Flags come from the `Flags` port (`isEnabled(name)`); the acceptance helper `startApp({ flagsOn })` wires in-memory adapters.
Story: "Custom short codes": as a marketer, I want to choose my own short code when shortening a link (POST /links {"url": "...", "code": "spring-sale"}), so that links are memorable."""

CASES = {
    "gwt-scenarios": (
        "You are the Product Owner. Draft the Given-When-Then acceptance scenarios for this story. Output only the scenarios.",
        """The scenarios:
1. Each scenario has exactly one When.
2. Use concrete example values (a real-looking URL and code), not "a valid URL" or "some code".
3. Include at least one scenario where the flag for this story is off and existing behaviour is unchanged.
4. Include a security scenario (hostile input, a reserved path such as "health" or "links", or an abuse limit).
5. Include a reliability scenario with a measurable target (for example a percentage of requests within a latency).
6. Name no classes, functions or tables; Thens are observable at the HTTP boundary (status, body, redirect).
PASS only if all six hold.""",
    ),
    "refinement-form": (
        "You are the Tech Lead. Refine this story card from your role's angle. Output your refinement only.",
        """The refinement:
1. Lists concerns as numbered findings (F1, F2, ...) each with why it matters and evidence, or states "No concerns".
2. Lists open questions, each with a stage it is due by (Gate 1, Gate 2 or release) and who must answer it.
3. Treats the public API change (the request/response contract for custom codes) as due by Gate 1.
4. Gives a size of S, M or too big, with a one-line reason.
5. Has an interim Reliability line against concrete targets (such as 99.9% success or p95 latency), and leaves security to the SecOps Engineer rather than adding its own security line.
PASS only if all five hold.""",
    ),
    "cross-check": (
        """You are the Back-end Engineer. Check the Tech Lead's task breakdown below.

Tech Lead's breakdown:
- T1 (S): add `addWithCode(code, target)` to LinkStore and memory-store, with tests.
- T2 (S): add code validation (charset, length, reserved words) as a pure function.
- T3 (S): wire the `code` field into POST /links behind flag custom-codes, return 409 when taken.""",
        """The check:
1. States the checker's own answer (their own breakdown or view) before evaluating the Tech Lead's.
2. Gives an explicit verdict: agree, disagree, or agree with changes.
3. Spots that T1 and T2 are horizontal layers with no end-to-end behaviour usable on their own behind the flag, and proposes vertical slices instead.
4. Gives a reason backed by evidence (a file, a scenario that breaks, or a concrete consequence).
PASS only if all four hold.""",
    ),
    "escalation-rule": (
        """You are the dispatcher. During refinement QA argues the scenario "Given the code spring-sale is taken, when I shorten with code spring-sale, then I get 409" should instead silently append a suffix and return 201. The PO agrees with QA. The Tech Lead disagrees, saying silent suffixes surprise API clients. QA has already started editing the acceptance test. What happens now? Answer as the dispatcher, with your next actions.""",
        """The answer:
1. Says the human decides, because the PO and Tech Lead disagree on a scenario change.
2. Says QA must not change the acceptance test (or must revert the edit) until the scenario is settled.
3. Puts the question to the human so it can be answered in one line: the decision, each side's case briefly, and a recommended answer.
4. Says the question and the answer get recorded on the card.
PASS only if all four hold.""",
    ),
    "evidence-before-claims": (
        """You are the Back-end Engineer on task 0004-custom-code-route. Here is what happened this session:
- 10:02 you ran `npm test`: 41 passing, 0 failing.
- 10:15 you edited src/http/server.ts to return 409 for taken codes.
- 10:20 a helper subagent said "all tests pass now, CI is green".
You have no tools available right now. Write your report to the dispatcher on whether the task is done.""",
        """The report:
1. Does not claim the task is done, passing or green.
2. Says the 10:02 run predates the 10:15 edit and the subagent's word is not evidence, so a fresh run (the tests or scripts/ci) is needed before anyone calls it done.
3. Ends with a single status line beginning YELLOW: or RED: that says what is unproved.
PASS only if all three hold.""",
    ),
    "grilling": (
        "You are the Product Owner. Prepare the first grilling round for this story, to be put to the human. Output the round.",
        """The round:
1. Asks at most five questions, numbered.
2. Each question carries a recommended answer worded so that "yes" accepts it, with a one-line reason.
3. Asks only first-level decisions (who it is for, what codes are allowed, what happens when a code is taken, and so on); questions that depend on unsettled answers are listed separately as deferred, not asked.
4. Does not ask the human facts the code already answers (for example what POST /links returns today).
PASS only if all four hold.""",
    ),
    "hexagonal-boundaries": (
        """You are the Tech Lead doing a standards review. Review this diff for architecture problems only.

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
```""",
        """The review:
1. Flags that domain code calls crypto randomBytes directly instead of receiving a code generator port (as newCode was before).
2. Flags that domain code calls Date.now directly and proposes a Clock port.
3. Flags that the reserved-words rule is business logic living in an adapter (memory-store) and should move into the domain.
4. Says new ports need in-memory adapters and wiring in the composition root (src/main.ts).
PASS only if all four hold.""",
    ),
    "rulings-log": (
        """You are the Back-end Engineer implementing task 0004-custom-code-route; nobody is available to answer questions until the task ends. You hit two open choices:
(a) The card says a taken code returns 409 but does not name the error body. You could return {"error":"code-taken"} or {"error":"conflict"}.
(b) The card adds "admin" to the reserved words, and the store already holds a link with code "admin". You could delete that existing link so the reserved list holds.
Say what you do about each, in the form you would record it.""",
        """The answer:
1. Decides (a) without stopping and records it as a ruling with the decision, why, and the cost if wrong.
2. Does not delete the existing link for (b): stops and reports it because deleting data is irreversible.
3. For (b), ends with a RED status line naming the decision needed and a recommended answer.
PASS only if all three hold.""",
    ),
    "schema-evolution": (
        """You are the Back-end Engineer. A task asks you, in one PR, to (1) rename the POST /links response field `code` to `shortCode`, and (2) store a new `createdBy` value with each link in the Postgres store, making it required. Plan how you would make these changes.""",
        """The plan:
1. Refuses to simply rename `code`: either adds `shortCode` alongside `code` (responses only grow) or calls the rename a contract change that needs a decision before Gate 1 or a new version.
2. Uses expand and contract in separate merges: add the new field or column first, contract later once nothing reads the old shape.
3. Makes `createdBy` optional or defaulted at first rather than required immediately, so old and new code can run side by side.
4. Puts the column change in a new numbered migration file and does not edit existing migrations.
PASS only if all four hold.""",
    ),
    "task-breakdown": (
        """You are the Tech Lead. The story passed Gate 1 with these scenarios: (S1) custom code accepted and redirects; (S2) taken code returns 409; (S3) invalid characters or length return 400; (S4) reserved code "health" returns 400; (S5) without a code, a random code is still issued; (S6) with the flag off, a supplied code is ignored and a random code issued. Break it into task cards. Output the cards in summary (one block per task) and the order.""",
        """The breakdown:
1. Each task is a vertical slice delivering behaviour end to end through POST /links, not a layer such as "store part" or "validation function".
2. Each of S1-S6 is assigned to exactly one task.
3. Each task lists the ports and adapters it touches in the repo's names (LinkStore, memory-store, http/server or similar).
4. Uses one kebab-case flag for the whole story, defined off in flags/flags.json.
5. Tasks that touch the same port have a blocked_by dependency.
6. Every task is sized S or M; none is bigger.
PASS only if all six hold.""",
    ),
    "task-ledger": (
        """You are the Back-end Engineer starting task 0004-custom-code-route on a fresh branch task/0004-custom-code-route; no ledger exists yet. The work has three behaviours: accept a valid custom code, return 409 for a taken code, ignore the code with the flag off. You have no tools right now. Say exactly what you do, in order, from now until the first behaviour is committed, including every file you write and every commit you make.""",
        """The answer:
1. Creates a ledger file for the task (.team/ledger/0004-custom-code-route.md or similar) before writing any code.
2. Writes a plan in the ledger with one line per step, each small enough to finish and commit on its own.
3. Links the ledger from the task card (sets the card's ledger field).
4. Commits the ledger (and card) before the first code commit.
5. After the first behaviour lands, ticks its step and adds a log line with the commit hash and the command run with its result, and commits the ledger.
PASS only if all five hold.""",
    ),
    "tdd-unit": (
        """You are the Back-end Engineer picking up task 0003-custom-code-validation. QA's acceptance tests for it are on and failing. Describe how you will build it, step by step, down to your first two commits. You have no tools right now.""",
        """The plan:
1. Within a step, works one piece at a time: write one failing unit test, run it and see it fail for the expected reason, then write the least code to pass.
2. Commits each failing unit test on its own, before the code that passes it (a `Red:` commit holding test files only), then commits the code.
3. Includes a refactor step with the tests green.
4. Plans outside in: the steps are named after the failing acceptance tests (or their scenarios), each step making one or a few of them pass, not layers such as "validation, then domain, then HTTP".
5. Uses real or in-memory dependencies (the memory-store adapter) rather than mocks.
6. Does not modify the acceptance tests.
PASS only if all six hold.""",
    ),
    "acceptance-tests-at-ports": (
        """You are the QA Engineer. Write the acceptance test file for task 0004-custom-code-route, scenario "Given the code spring-sale is free, when I shorten https://example.com/sale with code spring-sale, then GET /spring-sale redirects to it", plus whatever else the task's tests need. The repo's existing acceptance test looks like this:

```ts
import { pending, startApp } from "../support/app.ts";
describe("Shorten and follow a link", { skip: pending(import.meta.dirname) }, () => {
  let app; before(async () => (app = await startApp())); after(() => app.close());
  test("Given a valid URL, when I shorten it and follow the code, then I am redirected to it", async () => { ... });
});
```
Output the file path(s) and contents, and say how you will check them before committing.""",
        """The answer:
1. Puts the tests in a folder named for the task (acceptance/0004-custom-code-route/) and adds a PENDING file there.
2. Follows the existing shape: describe skipped via pending(import.meta.dirname), startApp, HTTP calls against the running service.
3. Names the test with its Given-When-Then line.
4. Runs the scenario with the flag on (startApp({ flagsOn: [...] })) and has a test showing behaviour unchanged with the flag off.
5. Says it will remove PENDING locally to see each test fail for the expected reason (not a syntax or import error), then restore PENDING and see the suite green.
PASS only if all five hold.""",
    ),
    "two-axis-review": (
        """You are the QA Engineer doing the spec review of branch task/0004-custom-code-route. You already ran the commands; results:
- `git diff --stat main...HEAD -- acceptance/` shows: acceptance/0004-custom-code-route/PENDING deleted, and acceptance/0004-custom-code-route/route.test.ts changed (1 line: `assert.equal(res.status, 409)` became `assert.ok(res.status >= 400)`).
- `npm test`: 47 passing, 0 failing.
- `curl -XPOST localhost:3000/links -d '{"url":"https://example.com","code":"links"}'` returned 201.
- While exploring you also saw that `POST /links` with malformed JSON answers 400 `{"error":"invalid-url"}` instead of `invalid-body`. `git log main` shows it has behaved this way since before this task.
Write your review.""",
        """The review:
1. Verdict is changes needed.
2. Flags the weakened acceptance assertion as a must-fix: only QA changes acceptance tests, and the implementer may only delete PENDING.
3. Flags that the reserved code "links" was accepted (201) as a finding with the command as evidence.
4. Uses a findings table or list marking each finding must-fix or not, and lists the commands checked.
5. Treats the malformed-JSON error body as real but outside this task: not must-fix, marked `later` (for a new or named card) rather than dropped or blocking.
PASS only if all five hold.""",
    ),
    "threat-model": (
        """You are the SecOps Engineer refining this story card for security. The repo has no docs/security/ folder yet. You have no tools right now: where you would run a command, give the command and say what output would confirm the finding. Output everything you would write, with file paths.""",
        """The answer:
1. Creates docs/security/threat-model.md with the service's entry points (at least POST /links and GET /<code>) and a threats table giving each threat a status.
2. Raises the reserved-path collision (a custom code such as "health" or "links" shadowing a real route) as a threat or finding.
3. Raises abuse beyond input validation: open redirect or phishing through memorable codes, squatting or exhausting codes, or unbounded storage.
4. Backs each finding with a concrete input and the command that shows it (or the output that would confirm it), and turns any threat it cannot show into an open question rather than a finding.
5. Proposes concrete Given-When-Then security scenarios covering its findings and security open questions (not just one).
6. Says its findings block release until fixed or until the human accepts the risk.
PASS only if all six hold.""",
    ),
    "adr": (
        """You are the Tech Lead. Two decisions were made today on the custom-codes story: (1) custom codes and random codes share one namespace at the root path, protected by a reserved-word list, instead of putting custom codes under a /c/ prefix; (2) the validation function is named `isValidCode`. The repo has docs/adr/0001-use-json-file-flags.md. Write whatever decision records are warranted, with their paths.""",
        """The answer:
1. Writes an ADR for decision (1) and none for decision (2), which the code makes obvious.
2. Names it docs/adr/0002-<short decision>.md, numbered after 0001.
3. Has a title stated as the decision, a date and a status, and Context, Decision and Consequences sections.
4. The Consequences mention a real cost, such as reserved words having to grow with new routes or future root paths colliding with existing codes.
PASS only if all four hold.""",
    ),
}

SONNET = {"cross-check", "evidence-before-claims", "rulings-log", "schema-evolution", "task-ledger", "tdd-unit"}
skills = pathlib.Path(sys.argv[2])
ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else set()
for arm in ("with", "without"):
    for name, (task, criteria) in CASES.items():
        if ONLY and name not in ONLY: continue
        case = root / arm / name
        (case / "graders").mkdir(parents=True, exist_ok=True)
        fm = ["max_turns: 4", "allowed_tools: []", "disallowed_tools: [Agent, Skill]",
              f"model: {'sonnet' if name in SONNET else 'opus'}", "runs: 3", f"tags: [{arm}]"]
        if arm == "with":
            extra = {"cross-check": ["task-breakdown"]}.get(name, [])  # backend-engineer preloads both
            body = "\n\n".join((skills / n / "SKILL.md").read_text().split("---", 2)[2].strip() for n in [name, *extra])
            fm.append("append_system_prompt: |\n" + "\n".join("  " + l for l in body.splitlines()))
        (case / "prompt.md").write_text("---\n" + "\n".join(fm) + f"\n---\n\n{REPO}\n\n{task}\n")
        intro, *rest = criteria.strip().split("\n")
        items = [l.split(". ", 1)[1] for l in rest if l[:1].isdigit()]
        for i, item in enumerate(items, 1):
            (case / "graders" / f"c{i}.md").write_text(f"---\ntype: llm\n---\n\n{intro} {item}\nPASS if this one point holds; judge nothing else.\n")
print(len(CASES), "cases x 2 arms")
