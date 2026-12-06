---
name: task-breakdown
description: Breaking an approved xp-team story into task cards. Use when the Tech Lead splits a story into tasks, or when checking someone's breakdown.
user-invocable: false
---

# Task breakdown

A task is one mergeable PR: half a day to one day of one agent's work, merged behind a flag the same day. Branch life caps task size.

## Rules

- **Vertical slices.** Each task delivers a thin end-to-end behaviour through the ports it names, usable on its own behind its flag. A task that is "the database part" or "the API part" is a horizontal layer; recut it.
- **Scenarios split, not copied.** Each of the story's scenarios lands in exactly one task. A task carries only its own scenarios, sharpened to the task's slice.
- **Ports named.** List every port and adapter the task touches, in the repo's own names (`LinkStore`, `memory-store`, `http/server`). Two tasks touching the same port get a `blocked_by` edge so they never run at once.
- **One flag per story**, named in kebab-case after the behaviour (`custom-codes`), set on every task card. Add it to the flag file, off, in the breakdown branch. Tests run with it on and off. The one exception: a story the card says qualifies under `docs/product/product-rules.md` (a defect fix that only changes already-broken behaviour) gets `flag: none` on its tasks and no flag-file change, and the breakdown summary names the rule.
- **Contract first.** If a later front-end task will call this API, the contract (route, request, response, errors) is its own first task.
- **Irreversible changes early.** A schema migration or a public contract change is its own task, ordered first, using expand and contract.
- **Sizes.** S is half a day or less, M up to a day. Anything bigger is split again.

## Output

One card per task at `.team/board/new-<slug>.md` in the worktree, from the card template, with `id: new-<slug>` (the dispatcher gives it its real id and fixes the references), `level: task`, `parent: <story id>`, `column: ready`, `role`, `flag`, `ports`, `blocked_by`, `size` and its scenarios. Then a short summary for the checker: the tasks in order, one line each, with the reason for each cut.
