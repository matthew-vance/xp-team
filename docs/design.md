# Agent and skill design for the AI software team

Approved by Matthew Vance on 2026-12-05. This copy matches the plugin as built: where a later decision changed the approved design, the text follows the decision, and an ADR under [`adr/`](adr/) records why.

## Summary

The team ships as one Claude Code plugin: 14 small role agents (one per role), about 20 shared practice skills, ten commands that only a human can start, and a handful of hooks. Any rule that must hold, whatever a prompt says, is enforced outside the prompts: by plugin hooks, by the target repo's CI script, and by a merge that only a human can run. The main session acts as dispatcher. It runs the commands, calls role agents as subagents, and keeps all state on the board and in a per-task ledger file, never in memory.

The first slice is the Product Owner, Tech Lead, QA Engineer and Back-end Engineer. Together they cover one task end to end, from intake to a merged change behind an off flag. They also exercise the riskiest rule in the design: QA owns the acceptance tests and the implementer cannot edit them.

The first slice runs entirely locally ([ADR 0002](adr/0002-run-the-first-pilot-locally.md)). A pull request is a branch plus a record file, and approving a gate means the human running `scripts/merge-pr` in their own terminal.

## Design principles

Six principles shape every choice below. Most come from a review of existing agent repos; the last two come from the workflow's core philosophies.

1. **Four layers, one job each.** Agents say who (a role's prompt, tools, model). Skills say how (reusable practices). Commands say when a human starts a flow. Hooks, CI and the human-only merge hold the rules that must never bend.
2. **The main session dispatches; role agents do not spawn agents.** Claude Code lets subagents nest, but nesting hides who did what. Role agents get no `Agent` tool. The dispatcher calls each role, so every handoff is visible in one place.
3. **The board is the shared memory.** A run never waits for a human. It ends, and the human's next move (an answer, a merge) starts the next run. Anything that must survive compaction goes in the task's ledger file.
4. **A cross-check is a separate context.** The checking role runs as its own subagent and works the problem before it reads the first role's output, so it can disagree without anchoring.
5. **Hard rules live outside prompts.** A prompt can ask; only a hook, a required check or a missing permission can forbid. Plugin agents ignore their own `hooks` and `permissionMode` fields, so all hooks sit in the plugin's `hooks/hooks.json` and key off the calling agent's name.
6. **Small and testable.** One agent per role, no per-language agents, plain skill descriptions instead of forceful trigger wording, and each skill tested with and without it before it ships.

## Role agents

Each of the 14 roles becomes one agent file. Management agents and checkers run on the strong model tier; bounded IC work runs on the standard tier. Implementers get a fresh git worktree per task. No role agent gets the `Agent` tool, and no agent can turn a flag on.

Every agent preloads three common skills: board-protocol, evidence-before-claims and cross-check. The table lists only the extra skills.

| Agent | Level | Tier | Writes | Never writes | Extra skills | Runs as |
| --- | --- | --- | --- | --- | --- | --- |
| product-owner | Management | Strong | Stories, acceptance criteria, backlog order, personas, product rules and notes under `docs/product/` | Code, tests | grilling, gwt-scenarios, refinement-form, escalation-rule | Read-only on code; no agent memory ([ADR 0007](adr/0007-keep-product-facts-on-the-board.md)) |
| tech-lead | Management for technical calls, IC otherwise | Strong | Task breakdown, ADRs, coding standards, standards review, code as an IC | Acceptance tests, flag state | grilling, task-breakdown, hexagonal-boundaries, two-axis-review, adr, escalation-rule, refinement-form | Worktree when coding |
| qa-engineer | IC | Strong | Acceptance tests, exploratory test reports, test framework | Production code | acceptance-tests-at-ports, gwt-scenarios, two-axis-review, refinement-form | Worktree |
| backend-engineer | IC | Standard | Server code, unit and contract tests, migrations, API docs | Acceptance tests, flag state, IaC | tdd-unit, hexagonal-boundaries, schema-evolution, task-ledger, rulings-log, task-breakdown | Worktree, turn cap |
| frontend-engineer | IC | Standard | Client code, unit and component tests, client instrumentation | Acceptance tests, flag state, IaC | tdd-unit, hexagonal-boundaries, task-ledger, rulings-log, analytics-events | Worktree, turn cap |
| devops-engineer | IC | Standard | Pipelines, IaC, flag definitions and tooling | Flag state, acceptance tests | flag-lifecycle, task-ledger, rulings-log | Worktree, turn cap |
| data-engineer | IC | Standard | Data models, schema standards, migration reviews, pipelines, data quality tests | Acceptance tests, flag state | schema-evolution, task-ledger | Worktree |
| product-manager | Management | Strong | Vision, roadmap, epics, success metrics | Code, tests | gwt-scenarios, refinement-form, escalation-rule | Read-only on code |
| delivery-lead | Management | Standard | Board flow, RAID log, human digest, retro proposals | Code, story content | flow-metrics, retro | Read-only on code |
| product-designer | IC | Standard | Flows, design specs, design system docs | Production code | gwt-scenarios, refinement-form | Read-only on code |
| secops-engineer | IC, findings block release | Strong | `docs/security/` (the threat model), security findings on cards, security CI config by PR (later) | Production code, tests, flag state | threat-model, gwt-scenarios, refinement-form, two-axis-review | Read-only on code; probes in scratch copies |
| sre | IC, budget breach halts features | Standard | SLOs, alert and dashboard IaC, runbooks, postmortems | Flag state | slo-spec, postmortem, refinement-form | Worktree |
| business-analyst | IC | Standard | KPI definitions, event specs on cards, analysis | Code | analytics-events, gwt-scenarios | Read-only on code |
| technical-writer | IC | Standard | Docs, READMEs, release notes, glossary | Code, tests | docs-update, adr | Docs paths only |

"Writes" is enforced by path rules in the plugin hook (see Guardrails), not only by the prompt. The first four rows are the first slice; secops-engineer joined after pilot 1. A plugin role with no `role_paths` entry, as in a repo set up before it joined, writes nothing.

## Shared practice skills

About twenty skills hold the practices more than one role reuses. They are model-invoked: a role agent preloads them through its `skills` field. Sixteen are built for the first slice, and threat-model came with SecOps; the rest wait until their roles join.

| Skill | What it holds | Used by | First slice |
| --- | --- | --- | --- |
| board-protocol | Where cards, PR records and ledgers live, what each column means, how to work in a worktree, what never to touch | All | Yes |
| evidence-before-claims | Nothing is done without a fresh command run and its output; every report ends with a red, yellow or green line | All | Yes |
| cross-check | The second-role form: work the item yourself first, then agree or disagree with reasons; findings stay open until checked | All | Yes |
| escalation-rule | An IC that needs a Given-When-Then change consults the PO and Tech Lead; if they disagree, a human decides; three loops without convergence go to the human | All | Yes |
| grilling | Interview the human round by round over the frontier of open decisions, each question with a recommended answer; look up facts yourself; end with a Shared understanding block the human confirms | PO, PM, Tech Lead | Yes |
| refinement-form | Concerns, open questions with the stage each must be answered by, a size bucket (S, M, too big); "no concerns" is valid | Refinement roles | Yes |
| gwt-scenarios | Writing Given-When-Then, including security, reliability and analytics scenarios and the default reliability targets | PO, PM, QA, BA, SecOps, Designer | Yes |
| task-breakdown | Vertical slices of half a day to a day, ports and adapters named, flag name, blocking edges, contract-first task for front/back splits | Tech Lead, engineers (who check it) | Yes |
| acceptance-tests-at-ports | Turning scenarios into executable tests at the ports, the pending set, how tests start gating at pickup | QA | Yes |
| tdd-unit | Outside in: each failing acceptance test drives red-green-refactor unit tests; unit tests only, never acceptance tests | Engineers | Yes |
| hexagonal-boundaries | Ports and adapters rules, what is exempt, how to name a new port | Tech Lead, engineers | Yes |
| two-axis-review | Spec review (does it do what the task says?) and standards review (is it built right?), run in separate contexts and never merged | QA (spec), Tech Lead (standards) | Yes |
| task-ledger | A progress file per task, kept from before the first code commit, that survives compaction, and how to resume from it | Engineers, dispatcher | Yes |
| rulings-log | Decide ordinary ambiguities and log each as "Ruling: what, why, cost if wrong"; stop only for irreversible, security-sensitive or out-of-worktree actions, or a broken plan | IC agents | Yes |
| schema-evolution | Expand and contract migrations, backward and forward compatibility, numbered scripts | Back-end, Data | Yes |
| adr | When to write an architecture decision record and its template | Tech Lead, Writer | Yes |
| flag-lifecycle | Flags with an owner, an expiry and a removal task; tests run with the flag on and off | Tech Lead, DevOps, engineers | Later |
| threat-model | Lightweight threat modelling per story in one living `docs/security/threat-model.md`, security findings that block release, and security scenarios | SecOps | Added after pilot 1 ([ADR 0013](adr/0013-let-secops-findings-block-release.md)) |
| slo-spec | SLIs, SLOs, error budgets and alert rules as IaC | SRE | Later |
| postmortem | Blameless postmortem template and root-cause routine | SRE, Delivery Lead | Later |
| analytics-events | Event specs and KPI definitions attached to stories | BA, Front-end | Later |
| docs-update and retro | Docs as part of done; retros that turn mistakes into checks | Writer; Delivery Lead | Later |

Skill wording stays plain and specific. Each skill is tested with and without it in the agent's context (see [`plugins/xp-team/evals/`](../plugins/xp-team/evals/)): the same prompt and rubric, with the skill preloaded and without.

## Human commands

Ten commands start every flow, and only a human can start them. Each is a skill with `disable-model-invocation: true`, so no agent can call one, and no command calls another. A command gathers evidence and runs role agents; it never records a human approval itself.

| Command | What it does | Roles it calls | First slice |
| --- | --- | --- | --- |
| /setup-team | Runs once per repo, and finishes a partial setup. Asks one question at a time, then writes `.team/config.json`, `docs/product/personas.md`, the board folders and a CLAUDE.md block on a `setup/xp-team` branch the human merges | None | Yes |
| /intake | A grilling session: the PO and Tech Lead prepare rounds, the human answers, until the card has a Shared understanding block the human confirms; the Tech Lead cross-checks it (standing in for the PM) | PO, Tech Lead | Yes |
| /refine | Runs one card to Gate 1. A card a human wrote alone gets the grilling session first. Then refinement forms (QA, SecOps and the Tech Lead's size and interim reliability line for a small, settled story; PO, Tech Lead, QA and SecOps otherwise), cross-checks of every finding, a capped revise loop, and a closing grilling round on human-only questions | PO, TL, QA, SecOps | Yes |
| /breakdown | Breaks a Gate-1-approved story into task cards with QA's pending acceptance tests, ending at Gate 2 ([ADR 0009](adr/0009-add-a-breakdown-command.md)) | TL, Back-end, QA, PO | Yes |
| /gate | Shows the checklist for Gate 1, 2, 3 or 4 with the evidence filled in, then names the exact `scripts/merge-pr` command that approves it | None (reads only) | Gates 1 to 3 |
| /pickup | Picks the next ready task in pull order, has QA delete its `PENDING` mark, and starts the implementer in a fresh worktree | QA, implementer | Yes |
| /review | Runs the spec, standards and security reviews in parallel fresh contexts, records each, and drives the capped fix loop to Gate 3 | QA, TL, SecOps, implementer | Yes |
| /release | Prepares a `release/<flag>` branch for Gate 4, refusing while a security finding on its cards is open: every card with the flag set to `released`, and the PR record with the rollback. The human commits the flag-on change and merges it. With `--off` it prepares `rollback/<flag>` the same way, moving the cards back to `deployed-off`; it takes a flag name or a story or task id ([ADR 0012](adr/0012-prepare-releases-with-a-command.md)) | None | Yes |
| /digest | Lists what waits on the human, stalled cards and time spent at each gate | Delivery Lead | Simple version |
| /team | A router: reads the board and says which command to run next | None | Yes |
| /retro | Turns the period's mistakes into proposed checks and standards for the human to accept | Delivery Lead | Later |

In the first slice, /digest is a plain board query and the dispatcher stands in for the Delivery Lead.

## Shared understanding before refinement

No card enters role-by-role refinement until the human and the agents agree on what it means. A grilling session gets there, modelled on the grilling skill in [mattpocock/skills](https://github.com/mattpocock/skills): the agent interviews the human until every open branch of the problem is resolved, then writes the result on the card for the human to confirm.

**How a session runs**

1. The agent treats the card as a tree of decisions, where each decision unlocks the ones that depend on it.
2. Each round asks only the frontier: decisions whose prerequisites are already settled. Later questions wait.
3. Each question is numbered, has a short title, and carries a recommended answer, worded so that "yes" accepts it.
4. Facts the agent can look up (the code, the docs, the board, the personas) it looks up itself. Only decisions go to the human.
5. The session ends when the frontier is empty and no assumption is left unstated. The agent writes a Shared understanding block on the card: problem, persona, outcome, scope in and out, draft Given-When-Then, terms defined, and open questions with their due stage.
6. The human confirms the block. Nothing moves on until they do.

**When it runs**

| Moment | Who leads | Covers |
| --- | --- | --- |
| /intake | PO, with the Tech Lead preparing technical questions | Every new epic, story or bug drafted with an agent |
| Start of /refine, for a card a human wrote alone | PO | The same ground, so the card matches an agent-aided intake |
| End of /refine, before Gate 1 | PO, with questions raised by any role | Open questions due before Gate 1 that only the human can decide |

Grilling needs the human in the conversation, and subagents can't talk to the human mid-run. So the session runs in the main session through the command, and the PO and Tech Lead are called as subagents to prepare questions and recommended answers for each round.

The first two moments are the same session: an agent-aided intake already produces a confirmed block, so /refine skips straight to the roles. New terms agreed in a session go into the project glossary, and a new persona goes into `docs/product/personas.md` ([ADR 0006](adr/0006-keep-personas-in-a-product-file.md)).

## Board, cards and handoffs

Every handoff is a change on a card plus an artifact the next role can check. No role passes work by talking to another role directly; the dispatcher reads the card and calls the next one.

The board is a port: cards live wherever the configured adapter keeps them, Markdown files in the repo by default or a tracker such as GitHub Issues ([ADR 0001](adr/0001-keep-the-board-in-the-repo.md), [ADR 0011](adr/0011-put-the-board-behind-a-port.md)). Everything else lives in the target repo:

| Thing | Path |
| --- | --- |
| Config | `.team/config.json` ([ADR 0003](adr/0003-use-json-for-team-config.md)) |
| Cards | `.team/board/<id>.md` with the `markdown` adapter, issues with `github-issues`; always a working copy at `.team/board/<id>.md` in the branch's worktree |
| PR records | `.team/prs/<branch>.md` |
| Task ledgers | `.team/ledger/<task id>.md` |
| Personas and product rules | `docs/product/` |
| Flags | the files the config names, every new flag off ([ADR 0004](adr/0004-keep-flags-in-a-repo-file.md)) |

**Main shows approved state; branches show work in flight.** A card's `column` on main is its last approved state: `new`, `approved` (Gate 1), `ready` (Gate 2), `deployed-off` (Gate 3) or `released`. An open `card/<id>` branch means the card is in intake or refinement, `qa/<story id>` means breakdown and acceptance tests, and `task/<task id>` means implementation or review. A gate waits on the human when its PR record says `Status: waiting for human`. With an external tracker, Gate 1 is approved by a listed human moving the card to `approved` in the tracker, agents move cards to later columns only after the gate's merge is on main, and the PR record keeps a snapshot of what was handed over.

**The board port** has eight operations: open, read, write and list cards, record a finding, check a Gate 1 approval, promote a card after its merge, and snapshot a card for a PR record. Commands use only these. `board.adapter` in the config picks a built-in adapter skill (`markdown`, `github-issues`) or `custom`, an adapter file in the team's repo that /setup-team writes with them, so any tracker an agent can reach works. `board.columns` maps xp-team's states to the team's own statuses.

**Each card carries a fixed set of fields** in front matter, so agents can parse it:

- Level (epic, story or task), parent, persona, and the Shared understanding block with who confirmed it and when
- Given-When-Then scenarios
- Ports and adapters touched, flag name, blocking edges (for tasks)
- Open questions, each with the stage it must be answered by
- Findings, each with its author role and whether a second role has checked it
- Size bucket, loop count, rank, and an expedite marker
- Evidence (commands run and their results)
- Path to the task ledger once work starts

**Handoffs for one task**

| Step | From | Artifact | To | Second-role check |
| --- | --- | --- | --- | --- |
| 1. Intake | Human with PO | Card with a Shared understanding block the human confirmed (or a card the human wrote alone) | Refinement | Tech Lead, standing in for the PM |
| 2. Refinement | PO, Tech Lead, QA | Grilling with the PO if the card skipped /intake, then one refinement form per role, then a closing grilling round | Gate 1 | Each finding checked by the affected role |
| 3. Gate 1 | Human | `scripts/merge-pr card/<id>` | Breakdown | n/a |
| 4. Breakdown | Tech Lead | Task cards with ports, flag, edges, size | Acceptance tests | Implementing role checks size, ports and slices |
| 5. Acceptance tests | QA | Tests under the task's folder, each with a `PENDING` mark, shown red with the mark removed | Gate 2 | PO checks the tests match the intent |
| 6. Gate 2 | Human | `scripts/merge-pr qa/<story id>` | Ready | n/a |
| 7. Pickup | Dispatcher, then QA | QA deletes the `PENDING` mark on the implementer's branch, so the tests now gate | Implementer | n/a |
| 8. Implementation | Engineer | Code and unit tests, ledger, rulings log | Review | Spec review by QA, standards review by Tech Lead, up to 5 fix rounds |
| 9. Gate 3 | Human | `scripts/merge-pr task/<id>`: merged and deployed with the flag off | Deployed | n/a |
| 10. Gate 4 | Human | /release prepares `release/<flag>`; the human commits the flag-on change and runs `scripts/merge-pr release/<flag>` | Released | PO and BA review the outcome later |

Pending tests live in the repo but the test runner skips them, so main stays green under trunk-based development. They start gating only on the branch that implements them. A defect fix that only changes already-broken behaviour may ship with no flag, under the repo's product rules ([ADR 0008](adr/0008-let-qualifying-defect-fixes-skip-the-flag.md)); its Gate 3 merge releases it.

## Guardrails

Each hard rule has two locks: a plugin hook that stops Claude early, and a second lock that stops everyone. The hook gives fast feedback; the second lock is the one that holds, because hooks run on one machine and only cover Claude.

The linchpin is identity. Agents commit as a separate identity, never as the human: in the local pilot, a SessionStart hook sets the git identity to `xp-team-bot` in any repo with `.team/config.json`, and `scripts/merge-pr` refuses that identity. Moving to GitHub means a GitHub App or machine user for the bot, so branch protection can tell agents and people apart.

| Rule | Plugin hook (stops Claude early) | Second lock (the real gate) |
| --- | --- | --- |
| Only QA edits acceptance tests | PreToolUse on Edit, Write and Bash denies writes under the acceptance-test path unless `agent_type` is qa-engineer | `scripts/ci` fails any non-`qa/*` branch whose acceptance-test diff does more than delete a `PENDING` mark |
| Only a human turns a flag on | Denies edits that switch a flag on, for every agent | Flag files change only through `scripts/merge-pr`, which the human runs and reviews |
| Only a human approves a gate | Denies running `scripts/merge-pr` and any other `human_only_commands` | `scripts/merge-pr` needs a TTY, refuses the bot identity, and runs main's copy of `scripts/ci` |
| Main stays green | Denies commits, merges, rebases and resets on main, and pushes to it | Main changes only through `scripts/merge-pr` after CI passes |
| Each role writes only its own paths | One path map per role, read from `.team/config.json` | Review of every change at its gate |
| Fewer than 3 task branches at once | None | /pickup refuses when 2 `task/*` branches are open |
| Loops stop and go to the human | None | `maxTurns` on each implementer, plus fix rounds counted in the ledger (5 at most) |
| SecOps findings block release | None: /release refuses while a finding is open, and only the human records an accepted risk | The Gate 4 checklist (Gate 3 for `flag: none`) lists open security findings, and the human's merge is the gate |
| Error budget spent halts flag-ons (later) | None | The SRE sets a budget flag the flag-on check reads |

Three details matter for the hook design:

- Agents shipped in a plugin ignore their own `hooks` and `permissionMode` fields, so every hook lives in the plugin's `hooks/hooks.json` and reads `agent_type` from its input ([hooks reference](https://code.claude.com/docs/en/hooks)). Plugin agents may arrive scoped (`xp-team:qa-engineer`); the guard strips the scope.
- Calls from the main session carry no `agent_type`. The guard applies its main-branch, flag and acceptance-test rules to the dispatcher too.
- A PreToolUse hook that times out lets the call through unless it is set to block on failure, so the guard sets `onFailure: block`.

## First slice

The first slice is the Product Owner, Tech Lead, QA Engineer and Back-end Engineer. It is the smallest team that can take one task from intake to a merged change with every cross-check and Gates 1 to 3 in place.

Back-end is the first engineer (decided 2026-12-05). Its acceptance tests sit at API ports, so they need no browser or UI tooling, and its work exercises hexagonal boundaries and schema changes, two of the workflow's harder rules. Front-end would add a design dependency the slice doesn't have yet.

**What the slice proves** (results of the first pilot in [pilot-1.md](pilot-1.md))

- One real task goes from /intake to merged on main, deployed with its flag off
- The back-end agent is blocked, by hook and by CI, when it tries to edit an acceptance test
- Every gate approval comes from the human; an agent attempt to approve is refused
- Spec and standards reviews run in separate contexts and can disagree
- A task interrupted mid-way resumes from its ledger without redoing finished steps
- The fix loop stops at its cap and hands the task to the human

**What is stubbed until later roles join**

| Missing role | Stand-in for the slice |
| --- | --- |
| Product Manager | The Tech Lead checks intake outlines |
| SRE | The refinement form has a reliability field; the Tech Lead fills it and marks it interim. SecOps joined after pilot 1 and owns security |
| Delivery Lead | The dispatcher runs flow; /digest is a plain board query |
| DevOps | The sample service's `scripts/ci`, `scripts/merge-pr` and flag file are set up by hand |
| Technical Writer, BA, Designer, Data | Out of scope; the Back-end agent writes API docs as part of done |

At Gate 4, /release prepares the branch and record, and the human commits the flag-on change and merges it. No agent can write that change.

## Repo and plugin layout

One repo holds the plugin, its own marketplace entry, the templates it writes into a target repo, and the tests for its skills and hooks. The plugin is named xp-team.

```
xp-team/
├── .claude-plugin/
│   └── marketplace.json          # this repo is its own marketplace
├── plugins/xp-team/
│   ├── .claude-plugin/plugin.json
│   ├── agents/                   # one file per role
│   │   ├── product-owner.md
│   │   ├── tech-lead.md
│   │   ├── qa-engineer.md
│   │   ├── backend-engineer.md
│   │   └── ...                   # the other 10 roles, added later
│   ├── skills/
│   │   ├── board-protocol/SKILL.md
│   │   ├── board-markdown/SKILL.md   # board adapters, one per tracker
│   │   ├── board-github-issues/SKILL.md
│   │   ├── cross-check/SKILL.md
│   │   ├── ...                   # practice skills (model-invoked)
│   │   ├── setup-team/SKILL.md   # commands: disable-model-invocation
│   │   ├── intake/SKILL.md
│   │   ├── refine/SKILL.md
│   │   ├── breakdown/SKILL.md
│   │   ├── gate/SKILL.md
│   │   ├── pickup/SKILL.md
│   │   ├── review/SKILL.md
│   │   ├── digest/SKILL.md
│   │   └── team/SKILL.md
│   ├── hooks/
│   │   ├── hooks.json            # all hooks live here
│   │   ├── guard.py              # one stdlib script, reads agent_type + config
│   │   └── bot-identity.sh       # commits as xp-team-bot in set-up repos
│   ├── templates/                # card, ledger, PR record, team config
│   └── evals/                    # skill tests: with and without the skill (scripts/gen_evals.py)
├── tests/                        # hook tests: allowed and denied calls per role
└── docs/
    ├── design.md                 # this document
    ├── pilot-1.md                # findings from the first pilot
    └── adr/
```

In a target repo, /setup-team adds only `.team/config.json`, the board folders, `docs/product/personas.md` and a CLAUDE.md block, all through one branch the human merges. The repo itself must provide `scripts/ci` and `scripts/merge-pr`. Agents read the config instead of guessing the repo's paths or flag files.

## Decisions

All seven choices that shaped the build were settled on 2026-12-05. D1 and D2 were then adjusted for the local pilot; the ADRs say how.

| # | Decision | Outcome | Why |
| --- | --- | --- | --- |
| D1 | Where the board lives | Behind a port: Markdown cards under `.team/board/` by default, or a tracker through an adapter ([ADR 0001](adr/0001-keep-the-board-in-the-repo.md), [ADR 0011](adr/0011-put-the-board-behind-a-port.md)); originally GitHub Issues with labels and a Project view | One system of record, versioned and reviewed with the code, that works with no hosting |
| D2 | Which identity agents act as | A separate bot identity: the git identity `xp-team-bot` for the local pilot, a GitHub App later ([ADR 0002](adr/0002-run-the-first-pilot-locally.md)) | Makes every gate approval provably human |
| D3 | First engineer in the slice | Back-end | Acceptance tests at API ports need no UI tooling; exercises hexagonal and schema rules |
| D4 | Model tiers | Strong tier for management roles, QA and SecOps; standard tier for implementers | Checkers and deciders gain most from the stronger model; bounded work is cheaper |
| D5 | Subagents or agent teams | Subagents called by the dispatcher now; revisit agent teams for refinement later | Agent teams are experimental and use far more tokens |
| D6 | Plugin name | xp-team | Short, says what it is |
| D7 | Pilot repo | A small sample service built for the pilot, in TypeScript on Node 26 ([ADR 0005](adr/0005-build-the-pilot-service-in-typescript.md)) | The pilot needs real gates without real risk |

Later decisions, each with its ADR: personas in a product file (0006), no agent memory for the PO (0007), a flag exemption for defect fixes (0008), the /breakdown command (0009) and light refinement for small, settled stories (0010).
