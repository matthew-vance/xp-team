---
name: hexagonal-boundaries
description: The xp-team ports-and-adapters rules. Use when designing, breaking down, writing or reviewing code that touches I/O: storage, network, clock, randomness, files or UI.
user-invocable: false
---

# Hexagonal boundaries

Domain logic sits behind **ports** wherever it meets I/O. Every database, queue, clock, random source, HTTP client, file and UI is an **adapter** behind a port.

- A port is a type the domain owns and the domain needs, named for what the domain asks (`LinkStore`, `Clock`, `CodeGenerator`), not for the technology. It lives with the domain code that uses it.
- An adapter implements a port for one technology (`memory-store`, `postgres-store`, `file-flags`) and lives beside it in the feature folder.
- Domain code receives its ports as arguments (`createLinks({ store, newCode })`) and never imports an adapter, `fs`, `http`, `Date.now` or `crypto` directly.
- Wiring happens in one place: the composition root (`src/main.ts`) and the test support helpers.
- Every port has an in-memory adapter, so most tests run with no integrated environment.
- Exempt: glue scripts, IaC modules and one-off tooling.

A new port gets a name from the domain's language, a doc comment saying what a caller needs that the signature does not, and an in-memory adapter in the same task. Follow the shapes already in the repo before inventing new ones.

In review, flag: domain code importing an adapter or an I/O module; an adapter holding business rules; a port named for a technology; wiring outside the composition root.
