---
name: board-protocol
description: How the xp-team board works in a repo with .team/config.json. Use before reading, writing or moving a card, opening a local PR, or working in a worktree.
user-invocable: false
---

# Board protocol

The board is the team's shared memory. Everything a later run needs lives in the repo: cards, PR records, ledgers. Nothing lives only in a conversation.

## Where things are

| Thing | Path |
|---|---|
| Config: paths, flags, main branch | `.team/config.json` |
| Personas: who the product is for | `docs/product/personas.md`, kept by the PO |
| Cards | `.team/board/<id>.md`, from `${CLAUDE_PLUGIN_ROOT}/templates/card.md` |
| PR records | `.team/prs/<branch with / replaced by ->.md`, from `${CLAUDE_PLUGIN_ROOT}/templates/pr-record.md` |
| Task ledgers | `.team/ledger/<task id>.md`, from `${CLAUDE_PLUGIN_ROOT}/templates/ledger.md` |
| Worktrees | `.claude/worktrees/<branch with / replaced by ->` |
| Acceptance tests | `<acceptance_tests>/<task id>/`, with a `PENDING` file until pickup |
| Flags | the files in `flags.files`, every new flag off |

A card id is `<number>-<slug>`, numbered across all levels: the next id is one more than the highest number on main or any open branch. Example: `0007-custom-codes`.

## Main shows approved state; branches show work in flight

Main only changes when the human runs `scripts/merge-pr <branch>`. That merge is the gate approval, and the `Merge <branch>` commit is its record. So:

- A card's `column` on main is its last approved state: `new` (a human wrote it, nothing approved yet), `approved` (story passed Gate 1), `ready` (task passed Gate 2), `deployed-off` (task passed Gate 3), `released` (the human turned the flag on).
- On a branch, set `column` to the value the card should have once the branch merges. The open branch itself says where the card is now.

| Open branch | Card is | Gate it ends at |
|---|---|---|
| `card/<story id>` | in intake or refinement | Gate 1 |
| `qa/<story id>` | in breakdown and acceptance tests | Gate 2 |
| `task/<task id>` | in progress or in review | Gate 3 |

A gate is waiting on the human when its branch is not merged into main and its PR record says `Status: waiting for human`. Records on main keep that status after the merge, so a record on main alone means nothing is waiting: the merge is the approval. Read state with git, not memory: `git branch --list 'card/*' 'qa/*' 'task/*' --no-merged main`, `git log --merges --oneline main`, and `git show <branch>:<path>`.

## Working on a branch

The main checkout stays on main with a clean tree, because the human merges from it. All work happens in a worktree:

```bash
f=$(git rev-parse --git-common-dir)/info/exclude; mkdir -p "${f%/*}"
grep -qx '.claude/worktrees/' "$f" 2>/dev/null || echo '.claude/worktrees/' >> "$f"   # keeps main's tree clean
git worktree add .claude/worktrees/<branch-dashed> -b <branch> main   # new branch
git worktree add .claude/worktrees/<branch-dashed> <branch>           # existing branch
```

Run every command in a worktree as `cd <absolute worktree path> && <command>`, and use absolute paths for file tools. The guard reads the leading `cd` to tell which branch you are on.

Commit small, one logical change per commit, with an imperative subject and a body that says why. Push nothing; there is no remote.

When a branch has merged, remove its worktree and branch: `git worktree remove .claude/worktrees/<branch-dashed> && git branch -d <branch>`. Commands do this for every merged branch when they start.

## Local PRs

A PR is a branch plus its record, committed on that branch. `scripts/merge-pr` refuses a branch without one. Fill every section of the record. For Gates 1 and 2, the two review sections hold the cross-check results instead. When the branch is ready, set `Status: waiting for human` and `Waiting since`, commit, and tell the human the exact command: `scripts/merge-pr <branch>`, run from the main checkout in their own terminal.

## Hands off

These belong to the human, and the guard refuses them: committing, merging, rebasing or resetting on main; running `scripts/merge-pr` or any command in `human_only_commands`; turning a flag on; writing a gate approval anywhere. A role writes only its paths in `role_paths`, and only QA writes acceptance tests. When the guard refuses a call, it is right: report what you needed and stop that line of work.
