---
name: board-github-issues
description: The board-protocol operations for the github-issues adapter, where each card is a GitHub issue reached with the gh CLI. Use with board-protocol when board.adapter in .team/config.json is "github-issues".
user-invocable: false
---

# Board adapter: github-issues

Each card is an issue in `board.repo` (`owner/name`; if missing, the repo `gh repo view --json nameWithOwner -q .nameWithOwner` names). `board.approvers`, if set, lists the GitHub logins whose move to approved counts at Gate 1, and then `gh` must be signed in as the team's bot account, never as an approver. This is an external adapter: follow board-protocol's five rules for one. Only the dispatcher runs `gh`; roles work on the worktree copy. Pass `-R <board.repo>` on every call.

## How a card maps to an issue

- **Title:** the card's `# <Title>`.
- **Body:** the line `<!-- xp-team card -->`, then a fenced `yaml` block holding the card's front matter, then the rest of the card from the story line down.
- **Labels:** `xp-team` on every card; `level:<epic|story|task>`; `col:<column>` for its approved column, set only by a human creating the card, by an approver moving it to `col:approved` at Gate 1, or by promote card; and while a branch is open, `flow:<refining|breaking-down|in-progress>` beside it, never in place of it.
- **Id:** the issue number padded to four digits, then a kebab-case slug of the title: issue 42 is `0042-custom-codes`. The id goes in the yaml block, and its number finds the issue again.
- **Closed** means `released`.

The label names here are the defaults; `board.columns` renames any of them (`{"approved": "status: ready for dev"}`), and every command below uses the mapped name. The `col:` label is the card's column. The `column` field in the yaml block is the column the open branch asks for; only promote card turns it into a label. A card a human opens with the `xp-team` label and no `col:` label is `new`; add `col:new` and fill the yaml block from the card template when you first read it.

## Operations

| Operation | How |
|---|---|
| open card | `gh issue create --title "<title>" --label xp-team --label level:<level> --body "<!-- xp-team card -->"` plus `--label col:new --label flow:refining` for a story from `/intake`, or `--label flow:breaking-down` for a task from breakdown (no `col:` until Gate 2 merges). The number is the last path segment of the URL it prints. |
| read card | `gh issue view <n> --json title,body,labels,updatedAt`. Write `.team/board/<id>.md` in the worktree as front matter (the yaml block), `# <title>` and the rest of the body, and save `updatedAt` to `.team/board/<id>.updated`. When a branch opens for the card, add its `flow:` label. With no branch open, return the card without writing a file. |
| write card | Check `updatedAt` still matches `.team/board/<id>.updated`; if not, read card again and re-apply the change. Then `gh issue edit <n> --title "<title>" --body-file <file>`, the body built as above from the worktree copy, and save the new `updatedAt`. Leave labels alone. |
| list cards | `gh issue list --label xp-team --label col:<column> --state all --limit 1000 --json number,title,labels,body`, adding `--label level:<level>` when filtering by level; filter on `parent` from each yaml block. Give each story and epic the column its children give it, as board-protocol says, before filtering by column. |
| record finding | In the worktree copy, add or update the Findings row, then write card. |
| check approval | With `board.gate1: merge`, as the markdown adapter does it. With no `board.approvers`, approved when the issue has `col:approved`; the events below still say who and when. Otherwise read the issue's events page by page, `gh api 'repos/<board.repo>/issues/<n>/events?per_page=100&page=<p>'`, until a page comes back short. Approved when the last `labeled` event for `col:approved` has no later `unlabeled` event for it and its `actor.login` is in `board.approvers`; its `actor.login` and `created_at` say who and when. The action that approves: an approver moves the issue to approved in GitHub, swapping its `col:new` label for `col:approved`. |
| promote card | With `board.gate1: merge`, after `Merge card/<id>` is on main, swap `col:new` for `col:approved`. Otherwise Gate 1 has nothing to promote: once check approval passes, remove a leftover `col:new` and comment `Gate 1 approved by <login> at <time>`. For Gates 2 and 3, first check `git log --merges --format=%s main` holds `Merge <branch>` for the card's gate. Then `gh issue edit <n> --remove-label col:<old> --remove-label flow:<flow> --add-label col:<new>` with the column from board-protocol's table, and `gh issue comment <n> --body "Gate <n> approved: Merge <branch> (<short sha>)"`. For `released`, also `gh issue close <n> --reason completed`. A task whose flag is on in main's flag file is promoted from `deployed-off` to `released` the same way, naming the flag commit. |
| snapshot card | `gh issue view <n> --json url,updatedAt` and the worktree copy. Paste the card under the record's Card snapshot heading as `### <id>`, the issue URL and `updatedAt`, then the card in a fenced `markdown` block. |

## Setting up

`/xp-team:setup-team` checks `gh auth status` and that `gh issue list -L 1` works. With `board.approvers` set, it also checks that `gh api user -q .login` is not one of them. If it is, stop: the agents would act as an approver, so nothing could tell their move from the human's. Say the bot needs its own GitHub account or app token. Then it creates the labels with `gh label create <name> --force`: `xp-team`; `level:epic`, `level:story`, `level:task`; `col:new`, `col:approved`, `col:ready`, `col:deployed-off`, `col:released`; `flow:refining`, `flow:breaking-down`, `flow:in-progress`. It adds `.team/board/` to `$(git rev-parse --git-common-dir)/info/exclude`, so worktree copies never get committed.

## Breaches to report

With `board.approvers` set, a card at `col:approved` no approver moved there; a card at `ready`, `deployed-off` or `released` whose gate merge is not on main, a `flow:` label with no open branch for the card, or a closed issue not at `released`. Report each to the human with the issue link; change nothing.
