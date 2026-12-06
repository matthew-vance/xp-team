# 7. Keep product facts on the board, not in agent memory

Status: accepted, 2026-12-05

## Context

The Product Owner declared `memory: project`, so Claude Code wrote memory into `.claude/agent-memory/` in the main checkout. The guard refused the write, and allowing it would leave main dirty, which blocks `scripts/merge-pr`. Agent memory also skips the gates.

## Decision

No agent declares memory. Lasting product facts go in `docs/product/` on the card branch, where the human reviews them at the gate.

## Consequences

Everything an agent remembers is in the repo and was approved. An agent can't learn quietly between sessions.
