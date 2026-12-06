# 5. Build the pilot service in TypeScript

Status: accepted, 2026-12-05

## Context

D7 chose a small sample service built for the pilot but left the stack open.

## Decision

The pilot service is TypeScript on Node 26, tested with `node --test`, with a hexagonal layout (a `LinkStore` port and an in-memory adapter).

## Consequences

No build step or test framework is needed, so the pilot adds no dependencies. The skills name `<name>.test.ts` in examples; other stacks should read that as their own convention.
