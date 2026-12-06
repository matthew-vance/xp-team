# 11. Put the board behind a port

Status: accepted, 2026-12-06. Amends [ADR 0001](0001-keep-the-board-in-the-repo.md).

## Context

ADR 0001 put cards in `.team/board/` for the local pilot. Teams already keep their work in GitHub Issues, Linear, Jira and the like, and xp-team should not care which one, as long as an agent can manage it. Until now board-protocol and eight commands read and wrote `.team/board/<id>.md` directly, so a second tracker meant rewriting all of them.

Looking at what is really tied to Markdown and git:

- Card content is already portable: the card template is plain Markdown.
- Work in flight, PR records, ledgers, acceptance tests and flags live in the repo, and gate approval is a human running `scripts/merge-pr`.
- Card storage is Markdown-specific: where a card is kept, how its id is picked, how its column is read and changed, and how to list and search cards. So is Gate 1, the one gate that approves only a card.

## Decision

The board is a port with eight operations, defined in board-protocol: open a card (which reserves its id), read a card, write a card, list cards, record a finding, check a Gate 1 approval, promote a card after its gate merges, and snapshot a card for a PR record. Commands name the operations and never the storage. Finding what waits on a gate stays a git query, the same for every adapter.

An adapter says how to do each operation with the tools at hand, and `.team/config.json` picks one with `board.adapter`. With no `board` key the adapter is `markdown`, which is today's behaviour, so repos already set up keep working. The plugin ships `markdown` and `github-issues` as skills. Any other tracker uses `custom`: the adapter is a Markdown file in the team's repo, `.team/board-adapter.md`, which /setup-team writes with the human from a template, so a team is never limited to the trackers the plugin knows. `board.columns` maps xp-team's states to the team's own status names, so xp-team fits an existing workflow instead of imposing one.

Git keeps everything else. Open `card/`, `qa/` and `task/` branches still show work in flight, and PR records and ledgers stay in `.team/`. Gates 2 and 3 change code and tests, so they are still approved by the human merging the branch with `scripts/merge-pr`, for every adapter.

Gate 1 is approved the way the adapter says, through an eighth operation, check approval. With the markdown board it is still the merge of `card/<id>`. With an external tracker, `board.gate1: move` (the default) means the human approves by moving the card to `approved` in the tracker, the way a team already works there. If `board.approvers` lists people, it counts only when the tracker's history shows one of them made the move; left empty, any move counts, and the only locks are the agents' rules and the guard. A team that wants Gate 1 locked as hard as a merge but cannot list approvers sets `board.gate1: merge`. With `move`, the `card/<id>` branch carries on into breakdown: `qa/<id>` starts from it, so its PR record and any product notes reach main with Gate 2's merge.

An adapter whose cards live outside the repo (an external tracker) follows five extra rules:

1. **Agents never approve.** Agents never move a card to `approved`. They move a card to `ready`, `deployed-off` or `released` only through promote card, after that gate's `Merge <branch>` commit is on main. While a branch is open the card carries an in-flight marker (`refining`, `breaking-down`, `in-progress`) beside its approved column, so people reading the tracker see the work, but agents still read work in flight from branches.
2. **Agents act as their own account when approvers are listed.** With `board.approvers` set, the tracker identity the agents use must not be one of them, or the history cannot tell the human's move from the bot's; setup checks this. Either way the guard refuses agent commands that set the approved column, as a first lock.
3. **The PR record keeps what was handed over.** A Gate 1 or Gate 2 record holds a snapshot of each card as handed over, because a tracker card can change after the human reads it.
4. **Only the dispatcher talks to the tracker.** Roles keep editing `.team/board/<id>.md` in the branch's worktree, now a working copy that git ignores. The dispatcher pulls it from the tracker before it calls a role and pushes it back after each commit, so role agents need no tracker access (the PO has no shell) and role_paths still limit who edits a card.
5. **Breaches are reported.** A card at `approved` whose move no listed approver made, or at a later column without its merge on main, is a breach, and `/xp-team:team` and `/xp-team:digest` report it.

The first external adapter is GitHub Issues through `gh`, with columns as `col:<column>` labels, in-flight markers as `flow:<marker>` labels, and approval read from the issue's label events.

## Consequences

Any tracker works with no change to the plugin: a team writes its adapter file at setup. A popular tracker can later get a built-in adapter skill, which is a tested version of that file. An agent needs a way to reach the tracker (a CLI or an MCP connector) as its own account, and the tracker must record who changed a card's status.

On an external tracker the human approves Gate 1 where they already look at the work, with no merge. Teams choose how hard that lock is: with approvers listed, it is the tracker's record of who moved the card, which needs the bot to have its own account; without, it is the guard and the agents' rules, which is simpler to set up but trusts the agents.

Card edits on an external tracker are not reviewed as diffs the way `.team/board/` edits are; the snapshot in the PR record is the reviewed copy. A person editing the card in the tracker while a branch is open can be overwritten by the next push, so the adapter checks the card has not changed since its last pull before it writes.

Keeping Gate 1 a merge on every tracker was considered. It needs no bot account, but it makes the human leave the tracker to approve a card that lives there.
