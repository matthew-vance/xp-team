# 6. Keep personas in a product file

Status: accepted, 2026-12-05

## Context

During the first intake, the grilling questions talked about "a user" with nothing to say who that was. The design had a persona field on each card but no place for the personas themselves.

## Decision

Personas live in `docs/product/personas.md`. `/xp-team:setup-team` asks for them and writes the file; board-protocol, grilling, refine, gate, the card template and the Product Owner read it, and a new persona agreed in a session is added there.

## Consequences

Every card names a persona from one reviewed list. Changing a persona goes through a gate like any other product decision.
