# 11. Put the board behind a port

Status: accepted, 2026-12-06. Amends [ADR 0001](0001-keep-the-board-in-the-repo.md).

## Context

ADR 0001 put cards in `.team/board/` for the local pilot. Teams already keep their work in GitHub Issues, Linear, Jira and the like, and xp-team should not care which one, as long as an agent can manage it. Until now board-protocol and eight commands read and wrote `.team/board/<id>.md` directly, so a second tracker meant rewriting all of them.

Looking at what is really tied to Markdown and git:

- Card content is already portable: the card template is plain Markdown.
- Work in flight, PR records, ledgers, acceptance tests and flags live in the repo, and gate approval is a human running `scripts/merge-pr`. None of that depends on where the card lives.
- Only card storage is Markdown-specific: where a card is kept, how its id is picked, how its column is read and changed, and how to list and search cards.

## Decision

The board is a port with seven operations, defined in board-protocol: open a card (which reserves its id), read a card, write a card, list cards, record a finding, promote a card after its gate merges, and snapshot a card for a PR record. Commands name the operations and never the storage. Finding what waits on a gate stays a git query, the same for every adapter.

Each tracker is an adapter skill, `board-<adapter>`, that says how to do each operation with the tools at hand. `.team/config.json` picks one with `board.adapter`. With no `board` key the adapter is `markdown`, which is today's behaviour, so repos already set up keep working.

Git keeps everything else. Open `card/`, `qa/` and `task/` branches still show work in flight, PR records and ledgers stay in `.team/`, and every gate, Gate 1 included, is still approved by the human merging its branch with `scripts/merge-pr`.

An adapter whose cards live outside the repo (an external tracker) follows four extra rules:

1. **Approved columns follow merges.** An agent may move a card to an approved column (`approved`, `ready`, `deployed-off`, `released`) only after the gate's `Merge <branch>` commit is on main. Commands promote cards when they start, as they already remove merged worktrees. While a branch is open the card carries an in-flight marker (`refining`, `breaking-down`, `in-progress`) beside its approved column, so people reading the tracker see the work, but agents still read work in flight from branches.
2. **The PR record freezes what was approved.** A Gate 1 or Gate 2 record holds a snapshot of each card as handed over, because a tracker card can change after the human reads it. The snapshot is what the merge approves.
3. **Only the dispatcher talks to the tracker.** Roles keep editing `.team/board/<id>.md` in the branch's worktree, now a working copy that git ignores. The dispatcher pulls it from the tracker before it calls a role and pushes it back after each commit, so role agents need no tracker access (the PO has no shell) and role_paths still limit who edits a card.
4. **The merge is the lock, not the tracker.** Trackers differ in what they let a bot change, so xp-team does not rely on their permissions. A card in an approved column with no matching merge on main is a violation, and `/xp-team:team` and `/xp-team:digest` report it.

The first external adapter is GitHub Issues through `gh`, with columns as `col:<column>` labels and in-flight markers as `flow:<marker>` labels.

## Consequences

Adding Linear, Jira or another tracker is one adapter skill and no change to the commands. An agent only needs a way to reach the tracker (a CLI or an MCP connector) and the seven operations.

The approval lock is the same for every tracker and needs no bot account in the tracker, but Gate 1 on an external tracker opens a branch that holds only the PR record and its snapshot.

Card edits on an external tracker are not reviewed as diffs the way `.team/board/` edits are; the snapshot in the PR record is the reviewed copy. A person editing the card in the tracker while a branch is open can be overwritten by the next push, so the adapter checks the card has not changed since its last pull before it writes.

Approving by moving the card in the tracker was considered. It would need the tracker to stop the bot from setting an approved column, which means a separate bot account and permissions that vary by tracker. It can be added later as an adapter option if a team wants it.
