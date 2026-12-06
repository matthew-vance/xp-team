# Board adapter: <tracker name>

<!-- The custom board adapter for this repo. xp-team's dispatcher reads this file with
the board-protocol skill whenever .team/config.json has "board": { "adapter": "custom" }.
Write each "How" so an agent with this repo's tools can do it with no other help: name
the CLI command, MCP tool or API call, and what to read from its output. Keep it short. -->

- Tracker: <name and where it lives, such as a project key or board URL>
- Reached with: <CLI and how it signs in, or the MCP connector, or the API and where its token comes from>
- Agents act as: <the account agents use; if board.approvers is set, it must not be one of them>
- xp-team's cards: <how to tell them apart: a label, component, project or field>
- Gate 1: <move or merge, as board.gate1 says; move only if the tracker records who changed a status>

## How a card maps to the tracker

- Title: <field>
- Body: <field; it holds the card's front matter as a fenced yaml block, then the card from the story line down>
- Column: <the status, label or field that holds the approved column; names from board.columns>
- In-flight marker: <a second label, field or tag, never the status itself>
- Level and parent: <issue types, a field, or parent links>
- Id: <the tracker's number padded to four digits, then a kebab-case slug of the title>

## Operations

| Operation | How |
|---|---|
| open card | <create the card with the xp-team marker, level and, for a story from /intake, column new and marker refining; for a task from breakdown, marker breaking-down and no column; return its number> |
| read card | <fetch it and write .team/board/<id>.md in the worktree; remember when it last changed> |
| write card | <check it has not changed since the last read, then save title and body; leave the column alone> |
| list cards | <query xp-team's cards by column, level or parent; give stories and epics the column their children give them, as board-protocol says> |
| record finding | <edit the Findings row in the worktree copy, then write card> |
| check approval | <for move: the card is at approved, and if board.approvers is set, where the tracker's history shows one of them moved it there; for merge: Merge card/<id> on main> |
| promote card | <after the gate's merge is on main, set the column; add a note naming the merge; close the card at released> |
| snapshot card | <the card's link, when it last changed, and its text, for the PR record's Card snapshot> |

## Breaches to report

<Anything this tracker can show that breaks board-protocol: a card at approved no approver moved there (when board.approvers is set), a later column without its merge, a marker with no open branch.>
