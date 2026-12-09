# xp-team

A Claude Code plugin that runs an XP-style software team: role agents, practice skills and guard hooks that take a rough idea through grilling, refinement, test-first implementation and review to a deploy behind a feature flag. The human approves every gate, and nothing reaches the main branch without them.

Status: early. The first slice runs **entirely locally**. A pull request is a branch plus a record file, and approval means a human running `scripts/merge-pr` in their own terminal. GitHub PRs and a bot account come later.

## The team

| Role | Kind | Owns |
|---|---|---|
| Product Owner | management | stories, Given-When-Then scenarios, backlog order, product decisions |
| Tech Lead | management | breakdown into tasks, technical decisions, standards review |
| QA Engineer | IC | acceptance tests at the ports, spec review |
| Back-end Engineer | IC | test-driven implementation of one task at a time |
| SecOps Engineer | IC, findings block release | the threat model, security findings, security review |

Each role is a subagent with its own practice skills preloaded (grilling, cross-check, task breakdown, hexagonal boundaries, TDD, two-axis review and more). Role agents never call each other: the main session runs the flow and calls them.

## The flow

| Step | Command | Ends at |
|---|---|---|
| Rough idea to a story card, through a grilling session with you | `/xp-team:intake <idea>` | card branch |
| Refinement by PO, Tech Lead, QA and SecOps, with every finding cross-checked by a second role | `/xp-team:refine <card id>` | **Gate 1**: you approve the story |
| Task cards, plus QA's acceptance tests, written first and pending | `/xp-team:breakdown <story id>` | **Gate 2**: you approve the tests |
| The next ready task, implemented test-first in its own worktree | `/xp-team:pickup [task id]` | task branch |
| Spec review (QA), standards review (Tech Lead) and security review (SecOps), with a capped fix loop | `/xp-team:review <task id>` | **Gate 3**: you approve the code, which deploys with its flag off |
| A release branch for the flag, refused while a security finding is open; you commit the flag-on change and merge it | `/xp-team:release <id or flag>` | **Gate 4**: release |
| A rollback branch; you commit the flag-off change and merge it | `/xp-team:release --off <id or flag>` | **Gate 4**: rollback |

Supporting commands:

- `/xp-team:setup-team` sets up a repo once.
- `/xp-team:team` says what to run next.
- `/xp-team:gate <n> <id>` shows a gate's checklist with the evidence filled in.
- `/xp-team:digest` lists what is waiting on you, what has stalled, and how long each gate took.

Only you can start these commands; the model cannot invoke them. Practice skills are not user-invocable.

## The board

Everything lives in the repo or, for cards, the tracker you choose, so any later session can pick up where the last one stopped:

- Cards: `.team/board/<id>.md` by default, GitHub issues with `"board": { "adapter": "github-issues" }`, or any tracker an agent can reach with `"adapter": "custom"` and an adapter file `/xp-team:setup-team` writes with you. `board.columns` maps xp-team's states to your own statuses ([ADR 0011](docs/adr/0011-put-the-board-behind-a-port.md))
- PR records: `.team/prs/<branch>.md`
- Task ledgers: `.team/ledger/<task id>.md`
- Personas: `docs/product/personas.md`
- Threat model: `docs/security/threat-model.md`
- Config: `.team/config.json`

Main always shows the last approved state. Open `card/*`, `qa/*` and `task/*` branches show the work in flight, each in its own worktree under `.claude/worktrees/`.

## Guardrails

- **A guard hook** (`hooks/guard.py`, stdlib Python) refuses agent calls that break the rules: writing to main, merging, approving, running human-only commands, turning a flag on, writing outside a role's paths, or anyone but QA touching acceptance tests.
- **Bot identity.** In a set-up repo, agents commit as `xp-team-bot`. This check must print nothing:

  ```bash
  git log main --first-parent --no-merges --author=xp-team-bot
  ```

- **The repo's own locks.** The guard binds only Claude. The repo also needs:
  - `scripts/ci`: the checks a PR must pass, including "only `qa/*` branches change acceptance tests".
  - `scripts/merge-pr`: a human-only merge that needs a TTY, refuses the bot identity, and runs main's copy of `scripts/ci`.

## Roadmap

**Done:** the first slice (the four roles above, sixteen practice skills, the human commands and the guard), piloted through Gates 1 to 4 on a sample service ([pilot 1](docs/pilot-1.md)). Then the SecOps Engineer and the threat-model skill ([ADR 0013](docs/adr/0013-let-secops-findings-block-release.md)).

**More roles.** They join later, in an order not yet set. Until each one joins, someone stands in for it.

| Role | Kind | Owns | Stand-in today |
|---|---|---|---|
| Product Manager | management | vision, roadmap, epics, success metrics | the Tech Lead checks intake outlines |
| Delivery Lead | management | board flow, RAID log, the human digest, retro proposals | the dispatcher runs the flow; `/xp-team:digest` is a plain board query |
| SRE | IC, a budget breach halts features | SLOs, alert and dashboard IaC, runbooks, postmortems | the Tech Lead fills interim reliability notes at refinement |
| DevOps Engineer | IC | pipelines, IaC, flag definitions and tooling | the repo's `scripts/ci` and flag file, set up by hand |
| Front-end Engineer | IC | client code, unit and component tests, client instrumentation | none (back-end only so far) |
| Data Engineer | IC | data models, schema standards, migration reviews, data quality tests | none |
| Product Designer | IC | flows, design specs, design system docs | none |
| Business Analyst | IC | KPI definitions, event specs on cards, analysis | none |
| Technical Writer | IC | docs, release notes, glossary | the Back-end Engineer writes API docs as part of done |

**More skills, arriving with those roles:**

| Skill | What it holds |
|---|---|
| flag-lifecycle | flags with an owner, an expiry and a removal task |
| slo-spec | SLIs, SLOs, error budgets and alert rules as IaC |
| postmortem | a blameless postmortem template and root-cause routine |
| analytics-events | event specs and KPI definitions attached to stories |
| docs-update | docs as part of done |
| retro | retros that turn mistakes into checks |

**Beyond the local pilot:**

- Real GitHub pull requests and reviews, with a bot account for agent commits and branch protection on main.
- A flag tool in place of the flag file.

## Install

```
/plugin marketplace add matthew-vance/xp-team
/plugin install xp-team@xp-team
```

Or try it from a checkout:

```bash
claude --plugin-dir path/to/xp-team/plugins/xp-team
```

Then, in the repo the team will work on, run `/xp-team:setup-team`. Start a new session after a plugin update: a running session keeps the skills it started with. Your own plugins and CLAUDE.md files load into the team's sessions too, so they shape what the agents write; start Claude without them if you want the team's output on its own terms.

## Development

```bash
just test
```

This runs the guard hook's tests.

Each practice skill has an eval in `plugins/xp-team/evals/`: the same prompt and per-criterion graders, run with the skill in the agent's context and without it. `just evals-gen` rewrites the cases after a skill changes, and `just evals` runs them (this costs API credits).

The design, the workflow it implements, and the decisions behind both are in [`docs/`](docs/).
