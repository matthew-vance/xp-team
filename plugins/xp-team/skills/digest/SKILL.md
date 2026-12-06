---
name: digest
description: List what waits on the human, stalled cards and branches, and time spent at each gate.
disable-model-invocation: true
---

# /digest

Read only: change no file, commit nothing, call no agent. Load `xp-team:board-protocol` and its adapter, then read the board with git and the adapter's list cards (read only: promote nothing) and report these short sections:

1. **Waiting on you.** Every unmerged branch whose PR record says `Status: waiting for human`, oldest first, with its gate, card title, how long it has waited (from `Waiting since`) and the action that approves it (for Gate 1, the one check approval names). Also any card with a question for the human.
2. **Stalled.** Unmerged `card/*`, `qa/*` and `task/*` branches older than 24 hours (first commit after main), cards with `loops` of 3, tasks at 5 fix rounds, and agent branches over the limit of 2 open `task/*` branches.
3. **Flow.** For each gate approved in the last 7 days, the time from `Waiting since` to its approval (the `Merge <branch>` commit, or for Gate 1 the time check approval gives); tasks at `deployed-off` waiting for their flag; and a count of cards per column, with each story and epic counted at the state its children give it (board protocol), not its stored column.
4. **Breaches.** Any card in an approved column without its gate's merge on main, and any other breach the adapter lists.

Keep it to what the human needs to act on; leave out empty sections.
