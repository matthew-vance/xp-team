---
name: board-markdown
description: The board-protocol operations for the markdown adapter, where cards are files under .team/board/ in the repo. Use with board-protocol when .team/config.json has no board key or board.adapter is "markdown".
user-invocable: false
---

# Board adapter: markdown

Cards are Markdown files at `.team/board/<id>.md`, fields in front matter, committed like code. Main holds every card's approved state, and a card changed on a branch reaches main only through the gate's merge. This is an internal adapter.

| Operation | How |
|---|---|
| open card | The number is one more than the highest card number on main or on any open branch: `git ls-tree -r --name-only <ref> .team/board/` for `main` and each branch from `git branch --list 'card/*' 'qa/*' 'task/*' --no-merged main`, plus the numbers in those branch names and the cards already in the current worktree. Pad it to four digits and add a kebab-case slug of the title. Nothing is written yet; the card file is created in the branch's worktree from the card template. |
| read card | In a worktree the file is already there. With no branch open, `git show main:.team/board/<id>.md`. |
| write card | Nothing beyond the commit: the file is the card. |
| list cards | For each file in `git ls-tree --name-only main .team/board/`, read its front matter with `git show main:<path>` and filter on `column`, `level` or `parent`. Give each story and epic the column its children give it, as board-protocol says, before filtering by column. |
| record finding | Edit the Findings table in the worktree's card and commit. |
| check approval | Approved when `git log --merges --format='%H %an %ad %s' main` has `Merge card/<id>`: that commit's author and date say who and when. The action that approves: `scripts/merge-pr card/<id>`, run by the human from the main checkout. |
| promote card | Nothing: the merged branch already set `column` on main. |
| snapshot card | Nothing: the card file is in the branch's diff. The PR record names its path. |
