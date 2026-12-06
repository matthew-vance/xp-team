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

Each role is a subagent with its own practice skills preloaded (grilling, cross-check, task breakdown, hexagonal boundaries, TDD, two-axis review and more). Role agents never call each other: the main session runs the flow and calls them.

## The flow

| Step | Command | Ends at |
|---|---|---|
| Rough idea to a story card, through a grilling session with you | `/xp-team:intake <idea>` | card branch |
| Refinement by PO, Tech Lead and QA, with every finding cross-checked by a second role | `/xp-team:refine <card id>` | **Gate 1**: you approve the story |
| Task cards, plus QA's acceptance tests, written first and pending | `/xp-team:breakdown <story id>` | **Gate 2**: you approve the tests |
| The next ready task, implemented test-first in its own worktree | `/xp-team:pickup [task id]` | task branch |
| Spec review (QA) and standards review (Tech Lead), with a capped fix loop | `/xp-team:review <task id>` | **Gate 3**: you approve the code, which deploys with its flag off |
| You turn the flag on | | **Gate 4**: release |

Supporting commands:

- `/xp-team:setup-team` sets up a repo once.
- `/xp-team:team` says what to run next.
- `/xp-team:gate <n> <id>` shows a gate's checklist with the evidence filled in.
- `/xp-team:digest` lists what is waiting on you, what has stalled, and how long each gate took.

Only you can start these commands; the model cannot invoke them. Practice skills are not user-invocable.

## The board

Everything lives in the repo, so any later session can pick up where the last one stopped:

- Cards: `.team/board/<id>.md`
- PR records: `.team/prs/<branch>.md`
- Task ledgers: `.team/ledger/<task id>.md`
- Personas: `docs/product/personas.md`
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

## Install

```
/plugin marketplace add matthew-vance/xp-team
/plugin install xp-team@xp-team
```

Or try it from a checkout:

```bash
claude --plugin-dir path/to/xp-team/plugins/xp-team
```

Then, in the repo the team will work on, run `/xp-team:setup-team`. Start a new session after a plugin update: a running session keeps the skills it started with.

## Development

```bash
just test
```

This runs the guard hook's tests.
