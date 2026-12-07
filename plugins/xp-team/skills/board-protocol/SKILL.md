---
name: board-protocol
description: How the xp-team board works in a repo with .team/config.json. Use before reading, writing or moving a card, opening a local PR, or working in a worktree.
user-invocable: false
---

# Board protocol

The board is the team's shared memory. Everything a later run needs lives in the repo or the team's tracker: cards, PR records, ledgers. Nothing lives only in a conversation.

## Where things are

| Thing | Where |
|---|---|
| Config: paths, flags, main branch, board adapter | `.team/config.json` |
| Personas: who the product is for | `docs/product/personas.md`, kept by the PO |
| Cards | wherever the board adapter keeps them, in the shape of `${CLAUDE_PLUGIN_ROOT}/templates/card.md` |
| The card being worked on | `.team/board/<id>.md` in the branch's worktree, whatever the adapter |
| PR records | `.team/prs/<branch with / replaced by ->.md`, from `${CLAUDE_PLUGIN_ROOT}/templates/pr-record.md` |
| Task ledgers | `.team/ledger/<task id>.md`, from `${CLAUDE_PLUGIN_ROOT}/templates/ledger.md` |
| Worktrees | `.claude/worktrees/<branch with / replaced by ->` |
| Acceptance tests | `<acceptance_tests>/<task id>/`, with a `PENDING` file until pickup |
| Flags | the files in `flags.files`, every new flag off |

A card id is `<number>-<slug>`, the number padded to four digits and unique across all levels. Example: `0007-custom-codes`. The adapter picks the number.

## The board port

`board.adapter` in the config names the adapter. With no `board` key it is `markdown`. The built-in adapters are skills, `xp-team:board-markdown` and `xp-team:board-github-issues`. Any other tracker uses `custom`: the adapter is the Markdown file `board.adapter_file` names (default `.team/board-adapter.md`) in the repo, written at setup from `${CLAUDE_PLUGIN_ROOT}/templates/board-adapter.md`, and it says how to do each operation with whatever reaches that tracker (a CLI, an MCP connector, an API). Read the adapter, skill or file, along with this skill, and reach cards only through these operations:

| Operation | Does |
|---|---|
| open card | Reserve the next id for a new card, given its title, level and parent. Returns the id. |
| read card | Put the card as it stands at `.team/board/<id>.md` in the worktree of the branch working on it, or return its approved state when no branch is open. |
| write card | Save the worktree's `.team/board/<id>.md` to the board, after the commit that changed it. |
| list cards | Cards in their approved state, filtered by column, level or parent, with their front matter. A story's or epic's column is the state its children give it (below), so filtering by column finds a story by that state. |
| record finding | Add or update a row in a card's Findings table. |
| check approval | Whether a story has passed Gate 1, who approved it and when, and the exact action that approves it. |
| promote card | Move a card to the column its gate's merge gave it, once that merge is on main. |
| snapshot card | The card's text as handed to a gate, for its PR record. |

Roles only ever read and edit `.team/board/<id>.md` in a worktree. The dispatcher runs the operations around them: read card before calling a role on a card, write card after each commit that changes one.

An adapter is internal when cards are files in the repo (`markdown`) and external when they live in a tracker (`github-issues`, or a `custom` one).

**The team's own workflow.** xp-team's columns and in-flight markers are names for states, not the tracker's names. An external board maps them to the team's own statuses, labels or fields with `board.columns`, for example `{"approved": "Ready for Dev", "in-progress": "In Progress"}`; a state left out uses the adapter's default name. Statuses the team has that xp-team does not use are left alone, and cards without the adapter's marker for xp-team cards (a label, project or component the adapter names) are not xp-team's to touch. Wherever this skill names a column or marker, use its mapped name in the tracker.

**Gate 1 on an external board.** `board.gate1` is `move` (the default for an external board) when a human passes Gate 1 by moving the card to `approved` in the tracker, or `merge` when Gate 1 is the merge of `card/<id>`, as with the markdown board, and promote card moves the story to `approved` after the merge.

`board.approvers` is optional. Left out or empty, any move to `approved` counts: agents never make that move, and the guard refuses the label writes it can see, but nothing checks who did it. Set it to a list of people and check approval also needs the tracker's history to show one of them made the move, which needs a tracker that records who changed a status and agents that act as their own account.

An external adapter follows five rules:

1. Agents never move a card to `approved` unless `board.gate1` is `merge` and the merge is on main: otherwise that move is the human's Gate 1 approval. They move a card to `ready`, `deployed-off` or `released` only through promote card, after the merge.
2. When `board.approvers` is set, agents use the tracker as their own account, never as an approver.
3. While a branch is open, the card shows that branch's in-flight marker beside its approved column, never in place of it, so people reading the tracker see the work. Agents still read work in flight from branches.
4. The working copy `.team/board/` is excluded from git, so cards never land on main.
5. Before writing, check the tracker's card has not changed since the last read; if it has, read it again, re-apply the change and say so.

## Main shows approved state; branches show work in flight

Main only changes when the human runs `scripts/merge-pr <branch>`. That merge is the gate approval for Gates 2 and 3, and the `Merge <branch>` commit is its record. Gate 1 is approved the way check approval says: with the markdown board it is the merge of `card/<id>` too; with an external board and `board.gate1: move` it is an approver moving the card to `approved` in the tracker. So:

- A card's approved column is one of: `new` (a human wrote it, nothing approved yet), `approved` (story passed Gate 1), `ready` (task passed Gate 2), `deployed-off` (task passed Gate 3), `released` (the human turned the flag on, or the task had `flag: none`). A rollback moves a task from `released` back to `deployed-off`.
- When work on a branch should move a card, set `column` in the worktree's card to the value it should have once the branch merges. The open branch itself says where the card is now. With an internal adapter that value is committed and the merge carries it; an external adapter keeps the approved column until promote card.

| Open branch | Card is | In-flight marker | Gate it ends at | Its merge promotes |
|---|---|---|---|---|
| `card/<story id>` | in intake or refinement | `refining` | Gate 1 | the story to `approved` (on an external board with `board.gate1: move` the approver's move does it, and the branch carries on into `qa/<story id>`) |
| `qa/<story id>` | in breakdown and acceptance tests | `breaking-down` | Gate 2 | each of the story's task cards to `ready` |
| `task/<task id>` | in progress or in review | `in-progress` | Gate 3 | the task to `deployed-off`, or `released` with `flag: none` |
| `release/<flag>` | being released (`/xp-team:release`); the human commits the flag-on change | `releasing` | Gate 4 | every task with that flag to `released` |
| `rollback/<flag>` | being rolled back (`/xp-team:release --off`); the human commits the flag-off change | `rolling-back` | Gate 4 | every task with that flag back to `deployed-off` |

Nothing moves a story or epic after Gate 1, so its state comes from its children: list cards with `parent: <id>` and take the least advanced of their approved columns, in the order `ready`, `deployed-off`, `released`. A story whose tasks are all `released` is released; one with any task still `ready` is `ready`. A story with no task cards in an approved column keeps its own column. An epic takes its state from its stories the same way. This is read, never written: no commit, no gate and no promote card changes a story's stored column, and it works the same for every adapter. Wherever a command reads a story's or epic's column, it means this state.

With `board.gate1: move`, `qa/<story id>` starts from `card/<story id>` when that branch is unmerged, so Gate 1's record and any product notes reach main with Gate 2's merge. A `card/` branch whose story passes check approval is no longer in refinement: treat it as part of the story's `qa/` work.

A gate is waiting on the human when its branch is not merged into main, its PR record says `Status: waiting for human`, and for Gate 1, check approval does not pass yet. Records on main keep that status after the merge, so a record on main alone means nothing is waiting: the merge is the approval. Read state with git, not memory: `git branch --list 'card/*' 'qa/*' 'task/*' --no-merged main`, `git log --merges --oneline main`, and `git show <branch>:<path>`. This is the same for every adapter.

A card in an approved column that check approval or the matching merge on main does not back (for a `ready` task, its story's `qa/` merge) is a breach: report it to the human and do not act on that column. The adapter skill lists any other breaches it can see.

## Starting a command

Every command that changes anything starts the same way, after loading this skill and the adapter:

1. Remove the worktree and branch of every merged branch: `git worktree remove .claude/worktrees/<branch-dashed> && git branch -d <branch>`.
2. Promote card for every card whose gate has merged but whose column has not moved yet. With the `markdown` adapter the merge already moved it, so there is nothing to do.
3. Read the plugin version from `"version"` in `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`. Set the PR record's `Plugin:` line to `xp-team <version>` whenever you write the record, and name the version in your report, so a session running stale skills shows in the record and the report.

## Working on a branch

The main checkout stays on main with a clean tree, because the human merges from it. All work happens in a worktree:

```bash
f=$(git rev-parse --git-common-dir)/info/exclude; mkdir -p "${f%/*}"
grep -qx '.claude/worktrees/' "$f" 2>/dev/null || echo '.claude/worktrees/' >> "$f"   # keeps main's tree clean
git worktree add .claude/worktrees/<branch-dashed> -b <branch> main   # new branch
git worktree add .claude/worktrees/<branch-dashed> <branch>           # existing branch
```

Run every command in a worktree as `cd <absolute worktree path> && <command>`, and use absolute paths for file tools. The guard reads the leading `cd` to tell which branch you are on.

To try code outside the branch (a mutation, a scratch implementation, a test against an older commit), make a scratch copy in a temporary folder with `git archive <commit> | tar -x -C <dir>`, then run in it with `cd <dir> && <command>`. Never `cp` from the acceptance-test folder: the guard reads any shell write that names that folder as an edit to it, and refuses it.

Commit small, one logical change per commit, with an imperative subject and a body that says why. Push nothing to git; there is no remote. An external adapter's tracker calls are not git pushes.

## Local PRs

A PR is a branch plus its record, committed on that branch. `scripts/merge-pr` refuses a branch without one. Fill every section of the record. For Gates 1 and 2, the two review sections hold the cross-check results instead. With an external adapter, the record's Card snapshot section holds snapshot card for each card the gate approves, taken when the status becomes waiting. When the branch is ready, set `Status: waiting for human` and `Waiting since`, commit, and tell the human the exact action: `scripts/merge-pr <branch>`, run from the main checkout in their own terminal, or for Gate 1 the action check approval names.

A record never leaves a check to someone ("the Tech Lead may confirm"). When a role's work raises a point for another role, the dispatcher puts it to that role before the gate and records the answer; anything only the human can decide goes in the record as a question for the human.

## Hands off

These belong to the human, and the guard refuses them: committing, merging, rebasing or resetting on main; running `scripts/merge-pr` or any command in `human_only_commands`; turning a flag on; writing a gate approval anywhere, including moving a card to `approved` in a tracker. Promoting a card before its merge is writing a gate approval too; the guard cannot see every tracker call, so that rule is yours to keep. A role writes only its paths in `role_paths`, and only QA writes acceptance tests. When the guard refuses a call, it is right: report what you needed and stop that line of work.
