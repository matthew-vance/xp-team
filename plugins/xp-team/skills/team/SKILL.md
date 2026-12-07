---
name: team
description: Read the board and say which xp-team command to run next.
disable-model-invocation: true
---

# /team

Read only: change no file and run no other command. Load `xp-team:board-protocol` and its adapter, read the board with git and the adapter's list cards, taking each story's and epic's state from its children as the board protocol says, and recommend the next move, most urgent first:

| Board state | Next move |
|---|---|
| No `.team/config.json` | `/xp-team:setup-team` |
| A breach (board protocol) | Tell the human: a card is in an approved column without its gate's merge |
| An unmerged branch's PR record says `waiting for human` (a record on main is already merged) | The human reviews it and approves: `scripts/merge-pr <branch>`, or for Gate 1 the action check approval names (`/xp-team:gate <n> <id>` for the checklist) |
| A `task/*` branch with no waiting record | `/xp-team:review <id>` if the ledger is complete, else `/xp-team:pickup <id>` to resume |
| A `card/*` branch whose story passes check approval (external board) and no `qa/*` branch | `/xp-team:breakdown <id>` |
| A `card/*` branch with no waiting record | `/xp-team:refine <id>` |
| A `qa/*` branch with no waiting record | `/xp-team:breakdown <story id>` to resume |
| A story `approved` with no task cards | `/xp-team:breakdown <story id>` |
| A task `ready` and fewer than 2 open `task/*` branches | `/xp-team:pickup` |
| A card `new` | `/xp-team:refine <id>` |
| A task `deployed-off` | `/xp-team:release <id or flag>` when the human wants it live (Gate 4) |
| A task `released` that misbehaves | `/xp-team:release --off <id or flag>` |
| Nothing in flight | `/xp-team:intake <idea>` |

Give the top recommendation with one line of why, then any others in a short list. `/xp-team:digest` gives the fuller picture.
