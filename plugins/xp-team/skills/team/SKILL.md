---
name: team
description: Read the board and say which xp-team command to run next.
disable-model-invocation: true
---

# /team

Read only: change no file and run no other command. Load `xp-team:board-protocol`, read the board with git, and recommend the next move, most urgent first:

| Board state | Next move |
|---|---|
| No `.team/config.json` | `/xp-team:setup-team` |
| An unmerged branch's PR record says `waiting for human` (a record on main is already merged) | The human reviews it and runs `scripts/merge-pr <branch>` (`/xp-team:gate <n> <id>` for the checklist) |
| A `task/*` branch with no waiting record | `/xp-team:review <id>` if the ledger is complete, else `/xp-team:pickup <id>` to resume |
| A `card/*` branch with no waiting record | `/xp-team:refine <id>` |
| A `qa/*` branch with no waiting record | `/xp-team:breakdown <story id>` to resume |
| A story `approved` on main with no task cards | `/xp-team:breakdown <story id>` |
| A task `ready` on main and fewer than 2 open `task/*` branches | `/xp-team:pickup` |
| A card `new` on main | `/xp-team:refine <id>` |
| A task `deployed-off` | Gate 4: the human turns its flag on when ready |
| Nothing in flight | `/xp-team:intake <idea>` |

Give the top recommendation with one line of why, then any others in a short list. `/xp-team:digest` gives the fuller picture.
