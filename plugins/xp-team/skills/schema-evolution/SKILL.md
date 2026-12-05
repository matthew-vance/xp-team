---
name: schema-evolution
description: Expand-and-contract schema and contract changes for xp-team back-end work. Use when a task changes stored data, a migration, a message or an API shape.
user-invocable: false
---

# Schema evolution

Every merge deploys, and flags keep old code paths alive, so old and new code run side by side. Every change to stored data, messages and API responses stays backward and forward compatible.

- **Expand, then contract, in separate merges.** Expand: add the new column, field or route, optional or defaulted, and write both shapes. Migrate the data. Contract, in a later task once nothing reads the old shape: remove it.
- **Numbered migrations.** One file per change under `migrations/`, named `<NNNN>-<what>.<ext>`, applied by automation, never edited after merge.
- **Readers tolerate what they do not know.** New fields are optional for old readers; unknown fields are ignored, not rejected.
- **API responses only grow.** Adding a field is safe; renaming, removing or changing a type is a new version or a contract change, due by Gate 1.

A migration that deletes or rewrites data is irreversible: stop and report it rather than ruling on it.
