#!/bin/sh
# Claude commits as the team bot in repos set up for xp-team, so history
# shows which commits came from agents and which merges came from a human.
[ -f "$CLAUDE_PROJECT_DIR/.team/config.json" ] || exit 0
cat >> "$CLAUDE_ENV_FILE" <<'ENV'
export GIT_AUTHOR_NAME="xp-team-bot" GIT_AUTHOR_EMAIL="xp-team-bot@localhost"
export GIT_COMMITTER_NAME="xp-team-bot" GIT_COMMITTER_EMAIL="xp-team-bot@localhost"
ENV
