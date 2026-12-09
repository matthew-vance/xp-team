#!/usr/bin/env python3
"""PreToolUse guard for the xp-team plugin.

Reads the hook payload on stdin and the target repo's .team/config.json, and
denies calls that break the team's hard rules. It only binds Claude: in the
local pilot the other lock is that merges to main go through scripts/merge-pr,
which a human runs in their own terminal.
"""

import fnmatch
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

QA = "qa-engineer"
TEAM_ROLES = {p.stem for p in (Path(__file__).resolve().parent.parent / "agents").glob("*.md")}
FILE_TOOLS = {"Write", "Edit", "NotebookEdit"}

# ponytail: keyword heuristic for "this shell command writes files". It misses
# writes hidden in scripts and over-blocks harmless ones (`| tee log`); the CI
# check on the acceptance-test diff is what actually holds the rule.
SHELL_WRITE = re.compile(
    r"(?<![0-9&])>(?!&)"
    r"|\b(rm|mv|cp|tee|touch|truncate|chmod|ln|dd|patch)\b"
    r"|\bsed\b[^;&|]*\s-i"
    r"|\bperl\b[^;&|]*\s-\w*i"
    r"|\bgit\s+(rm|mv|checkout|restore|apply|reset|stash)\b"
)

MAIN_WRITE = re.compile(r"\bgit\s+(?:-[Cc]\s+\S+\s+)*(commit|merge|rebase|cherry-pick|revert|reset|pull|am)\b")


# ponytail: follows `cd DIR` and `git -C DIR`, which is how the team's
# commands reach worktrees. Variables, subshells and pushd are not followed.
CD = re.compile(r"""(?:^|&&|\|\||;)\s*cd\s+("[^"]+"|'[^']+'|[^\s;&|]+)""")
GIT_C = re.compile(r"""\bgit\s+-C\s+("[^"]+"|'[^']+'|[^\s;&|]+)""")


def command_dirs(command: str, cwd: Path) -> list[Path]:
    """Every directory the command acts in; a command that names none acts in cwd."""
    found = [m.group(1).strip("'\"") for pattern in (CD, GIT_C) for m in pattern.finditer(command)]
    return [cwd / Path(d).expanduser() for d in found] or [cwd]


def find_root(start: Path) -> Path | None:
    for directory in [start, *start.parents]:
        if (directory / ".git").exists():
            return directory
    return None


def load_config(root: Path) -> dict | None:
    path = root / ".team/config.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


def mentions(command: str, rel_path: str) -> bool:
    return re.search(r"(?<![\w-])" + re.escape(rel_path.rstrip("/")) + r"(?![\w-])", command) is not None


ABS_PATH = re.compile(r"""(?<![\w./~-])~?/[^\s;&|<>'"]*""")


def outside_paths_removed(command: str, roots: list[Path]) -> str:
    """The command without absolute paths outside the repos, such as a scratch copy under /tmp."""
    resolved = [r.resolve() for r in roots]

    def keep(match: re.Match) -> str:
        path = Path(match.group(0)).expanduser().resolve()
        return match.group(0) if any(path.is_relative_to(r) for r in resolved) else ""

    return ABS_PATH.sub(keep, command)


def flag_on_count(text: str, config: dict) -> int:
    return len(re.findall(config["flags"]["on_pattern"], text))


def check_file(agent: str | None, tool: str, tool_input: dict, root: Path, config: dict) -> str | None:
    target = Path(tool_input.get("file_path") or tool_input.get("notebook_path"))
    rel = target.relative_to(root).as_posix()

    if rel.startswith(config["acceptance_tests"]) and agent != QA:
        return "Only the qa-engineer edits acceptance tests. Ask QA, or follow the escalation rule to change the criteria."

    if rel in config["flags"]["files"]:
        if tool == "Edit":
            before, after = tool_input.get("old_string", ""), tool_input.get("new_string", "")
        else:
            before = target.read_text() if target.exists() else ""
            after = tool_input.get("content", "")
        if flag_on_count(after, config) > flag_on_count(before, config):
            return "Only a human turns a flag on (Gate 4). Leave new flags off."

    allowed = config.get("role_paths", {}).get(agent) if agent else None
    if allowed is None and agent in TEAM_ROLES:
        allowed = []  # a role that joined after setup writes nothing until the config names its paths
    if allowed is not None and not any(fnmatch.fnmatchcase(rel, glob) for glob in allowed):
        return f"{agent} may only write {', '.join(allowed) or 'nothing (add it to role_paths in .team/config.json)'} in this repo; {rel} is outside that."
    return None


def current_branch(root: Path) -> str:
    result = subprocess.run(["git", "-C", str(root), "symbolic-ref", "--short", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip()


def pushes_to_main(command: str, on_main: bool, main: str) -> bool:
    for segment in re.split(r"&&|\|\||;|\|", command):
        try:
            tokens = shlex.split(segment)
        except ValueError:
            tokens = segment.split()
        if "git" not in tokens or "push" not in tokens[tokens.index("git"):]:
            continue
        args = tokens[tokens.index("push", tokens.index("git")) + 1:]
        positional = [arg for arg in args if not arg.startswith("-")]
        if len(positional) < 2:
            if on_main:
                return True
            continue
        for refspec in positional[1:]:
            destination = refspec.lstrip("+").split(":")[-1]
            if destination in (main, f"refs/heads/{main}"):
                return True
    return False


def check_bash(agent: str | None, command: str, roots: list[Path], config: dict) -> str | None:
    # Each segment that writes, minus paths outside the repos, is what can touch them.
    writing = [
        outside_paths_removed(segment, roots)
        for segment in re.split(r"&&|\|\||;|\|", command)
        if SHELL_WRITE.search(segment)
    ]

    if agent != QA and any(mentions(w, config["acceptance_tests"]) for w in writing):
        return "Only the qa-engineer changes acceptance tests, including the pending mark."

    flags = config["flags"]
    if any(mentions(w, f) for w in writing for f in flags["files"]):
        return "Change flag files with Edit or Write, never the shell, so the flag-on check can see it."
    for human_only in config.get("human_only_commands", []):
        if human_only in command:
            return f"Only a human runs {human_only}."

    # Every gate is a PR only a human may approve and merge.
    if re.search(r"\bgh\s+pr\s+review\b[^;&|]*\s(--approve|-a)\b", command) or re.search(
        r"\bgh\s+api\b[^;&|]*/reviews\b[^;&|]*APPROVE", command
    ):
        return "Only a human approves a gate PR."
    if re.search(r"\bgh\s+pr\s+merge\b", command) or re.search(r"\bgh\s+api\b[^;&|]*/pulls/\d+/merge\b", command):
        return "Only a human merges a gate PR."

    # ponytail: on an external board, Gate 1 is a human moving the card to
    # approved. Catches gh label writes only; the adapter's approver check on
    # the tracker's history is what actually holds the rule.
    approved = re.escape(config.get("board", {}).get("columns", {}).get("approved", "col:approved"))
    if re.search(rf"\bgh\s+(issue\s+(edit|create)|api)\b[^;&|]*(--add-label|--label|-l|/labels)\b[^;&|]*{approved}", command):
        return "Only a human approves Gate 1 by moving a card to approved."

    main = config["main_branch"]
    on_main = any(current_branch(root) == main for root in roots)
    if re.search(rf"\bgit\b[^;&|]*\b(branch\s+-f\s+{main}|update-ref\s+refs/heads/{main})\b", command) or (
        MAIN_WRITE.search(command) and on_main
    ):
        return f"Only a human changes {main}: work on your own branch and hand it over for review."
    if pushes_to_main(command, on_main, main):
        return f"Never push to {config['main_branch']}; push a short-lived branch and open a PR."
    return None


def main() -> int:
    payload = json.load(sys.stdin)
    tool, tool_input = payload["tool_name"], payload.get("tool_input", {})
    agent = payload.get("agent_type")
    if agent:
        agent = agent.rsplit(":", 1)[-1]  # plugin agents may arrive scoped, e.g. xp-team:qa-engineer

    if tool in FILE_TOOLS:
        target = Path(tool_input.get("file_path") or tool_input.get("notebook_path"))
        root = find_root(target.parent)
    elif tool == "Bash":
        roots = [r for d in command_dirs(tool_input.get("command", ""), Path(payload["cwd"])) if (r := find_root(d))]
        root = roots[0] if roots else None
    else:
        return 0
    if root is None:
        return 0

    try:
        config = load_config(root)
    except (OSError, ValueError) as error:
        print(f"xp-team guard: cannot read {root}/.team/config.json: {error}", file=sys.stderr)
        return 2
    if config is None:
        return 0  # ponytail: repos without /setup-team are not guarded

    if tool == "Bash":
        reason = check_bash(agent, tool_input.get("command", ""), roots, config)
    else:
        reason = check_file(agent, tool, tool_input, root, config)
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"xp-team guard: {reason}",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
