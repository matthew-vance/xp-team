---
name: setup-team
description: Set up the xp-team board, config and guardrails in this repo, through one PR the human merges.
disable-model-invocation: true
---

# /setup-team

You are the dispatcher, setting up a repo for the xp-team once. Everything lands through one local PR the human reviews.

1. **Check.** Load `xp-team:evidence-before-claims` for the report's status line. If `.team/config.json` exists, check for the other pieces step 3 writes: `docs/product/personas.md`, the board (`.team/board/` for the markdown adapter, the labels for an external one), `.team/prs/`, `.team/ledger/`, the `CLAUDE.md` block, the `.gitignore` line, and a `role_paths` entry for every role in the template (a role that joined the plugin later writes nothing until it has one). If all are there, say the repo is set up, show the config, and stop. Otherwise ask only the questions the missing pieces need, and write only those pieces in step 3. The repo must be a git repo whose working tree is clean on its main branch.

2. **Ask, one question at a time,** each with a recommended answer read from the repo itself (`package.json`, the test layout, existing scripts), worded so "yes" accepts it. End your turn after each question.
   1. The main branch name.
   2. The acceptance-test folder, and how a test is skipped while its task folder holds a `PENDING` file. Confirm the runner and the helper that checks for it.
   3. The flag files, and the pattern that marks a flag on.
   4. The paths each role may write: product-owner, tech-lead, qa-engineer, backend-engineer, secops-engineer. Start from `${CLAUDE_PLUGIN_ROOT}/templates/team-config.json`.
   5. Commands only a human may run, such as a merge script or a flag tool.
   6. Where cards live: the board adapter. Offer `markdown` (cards in `.team/board/`, recommended when nothing else is in use) and `github-issues` (recommended when the repo's GitHub remote already uses issues), and `custom` for any other tracker an agent can reach (Jira, Linear, a CLI, an MCP connector). For an external board, also ask how the team's own statuses map to xp-team's states (`board.columns`), and whether Gate 1 is approved by moving the card (`board.gate1: move`, recommended) or by a merge. For `move`, offer `board.approvers`: leave it empty so any move counts (recommended to start), or list the people whose move counts, which needs a tracker that records who changed a status and agents with their own account. For `custom`, ask one question at a time how the tracker does each operation in `${CLAUDE_PLUGIN_ROOT}/templates/board-adapter.md`, trying each read-only call to check it works. For `github-issues`, confirm `board.repo`.
   7. Who the product is for: the first personas, one or two lines each (who they are, what they want, how they use the product). Recommend them from the README and the code's entry points.

3. **Write.** Create branch `setup/xp-team` in a worktree at `.claude/worktrees/setup-xp-team`, after excluding `.claude/worktrees/` as the board protocol shows. Write:
   - `.team/config.json` from the answers, with `board.adapter`, and for an external board `board.columns`, `board.gate1` and any `board.approvers` (plus `board.repo` for `github-issues`).
   - `docs/product/personas.md` from the answers: one heading per persona, with what they want, what they care about and how they use the product.
   - `.team/prs/` and `.team/ledger/`, each with a `.gitkeep`, and `.team/board/` with one too for the markdown adapter. For an external adapter, do its setup instead, as its adapter says, and list in the record what it created in the tracker. For `custom`, write `.team/board-adapter.md` from the template with the answers; it is reviewed in this PR like the rest.
   - A block in `CLAUDE.md`, created if missing, between `<!-- xp-team -->` and `<!-- /xp-team -->`, saying the repo is run by the xp-team plugin, that `/xp-team:team` says what to do next, and that main changes only through `scripts/merge-pr`.
   - `.claude/worktrees/` in `.gitignore`.
   - The PR record at `.team/prs/setup-xp-team.md`, with `Status: waiting for human`.

4. **Check the locks.** The repo needs `scripts/ci` (the checks a PR must pass, including the rule that only `qa/*` branches change acceptance tests) and `scripts/merge-pr` (a human-only merge that runs main's `scripts/ci`). If either is missing, say so in the record and the report: the guard alone only binds Claude.

5. **Commit and report.** Commit on the branch, and tell the human to review it and run `scripts/merge-pr setup/xp-team` from the main checkout. Start a new session afterwards so the bot identity hook applies. End with the evidence status line.
