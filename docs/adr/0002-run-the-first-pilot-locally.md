# 2. Run the first pilot locally

Status: accepted, 2026-12-05

## Context

The design relied on GitHub for its second locks: a bot GitHub App (D2), CODEOWNERS, branch protection and Actions. The pilot brief said to push nothing and keep everything local.

## Decision

A pull request is a `card/`, `qa/` or `task/` branch plus a record in `.team/prs/`. Approval is the human running `scripts/merge-pr <branch>` in their own terminal; it needs a TTY, refuses the `xp-team-bot` identity, and runs main's copy of `scripts/ci`. A SessionStart hook makes agents commit as `xp-team-bot` in set-up repos.

## Consequences

Every gate is still provably human: `git log main --first-parent --no-merges --author=xp-team-bot` must print nothing. The locks hold only on the human's machine, since nothing stops a person from committing to main by hand. Real PRs and a bot account are on the roadmap.
