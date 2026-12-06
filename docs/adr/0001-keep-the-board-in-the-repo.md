# 1. Keep the board in the repo

Status: accepted, 2026-12-05. Amended by [ADR 0011](0011-put-the-board-behind-a-port.md): cards can live in any tracker behind a port.

## Context

The approved design (D1) put the board in GitHub Issues, with `col:*` and `gate-N:waiting` labels and a Project view. The first pilot had to run with nothing pushed, and the agents need a board they can read and write with plain file tools.

## Decision

Cards are Markdown files under `.team/board/`, with fields in front matter. A card's `column` on main is its last approved state; an open `card/`, `qa/` or `task/` branch shows work in flight, and a PR record's `Status: waiting for human` replaces the `gate-N:waiting` label.

## Consequences

Board changes are reviewed at the same gates as code, and a later session can resume from the repo alone. There is no board view beyond `/xp-team:team` and `/xp-team:digest`, and moving to GitHub later means mapping columns to labels.
