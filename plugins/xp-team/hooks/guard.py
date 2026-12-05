#!/usr/bin/env python3
"""PreToolUse guard for the xp-team plugin.

Reads the hook payload on stdin and the target repo's .team/config.json, and
denies calls that break the team's hard rules. It is the early lock only: CI
checks, branch protection and the bot account's permissions are the real ones.
"""

import fnmatch
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

QA = "qa-engineer"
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
    if allowed is not None and not any(fnmatch.fnmatchcase(rel, glob) for glob in allowed):
        return f"{agent} may only write {', '.join(allowed) or 'nothing'} in this repo; {rel} is outside that."
    return None


def current_branch(root: Path) -> str:
    result = subprocess.run(["git", "-C", str(root), "symbolic-ref", "--short", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip()


def pushes_to_main(command: str, root: Path, main: str) -> bool:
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
            if current_branch(root) == main:
                return True
            continue
        for refspec in positional[1:]:
            destination = refspec.lstrip("+").split(":")[-1]
            if destination in (main, f"refs/heads/{main}"):
                return True
    return False


def check_bash(agent: str | None, command: str, root: Path, config: dict) -> str | None:
    writes = SHELL_WRITE.search(command) is not None

    if agent != QA and writes and mentions(command, config["acceptance_tests"]):
        return "Only the qa-engineer changes acceptance tests, including the pending mark."

    flags = config["flags"]
    if writes and any(mentions(command, f) for f in flags["files"]):
        return "Change flag files with Edit or Write, never the shell, so the flag-on check can see it."
    if any(c in command for c in flags.get("enable_commands", [])):
        return "Only a human turns a flag on (Gate 4)."

    prefix = re.escape(config["gate_label_prefix"])
    if re.search(r"\bgh\b[^;&|]*label[^;&|]*" + prefix, command):
        return "Only a human approves a gate; gate labels come from the gate-owner Action."
    if re.search(r"\bgh\s+pr\s+review\b[^;&|]*\s(--approve|-a)\b", command):
        return "Only a human approves a PR (Gate 3)."
    if re.search(r"\bgh\b", command) and any(p in command for p in config.get("approval_phrases", [])):
        return "Only a human posts gate approvals."

    if pushes_to_main(command, root, config["main_branch"]):
        return f"Never push to {config['main_branch']}; push a short-lived branch and open a PR."
    return None


def main() -> int:
    payload = json.load(sys.stdin)
    tool, tool_input = payload["tool_name"], payload.get("tool_input", {})
    agent = payload.get("agent_type")

    if tool in FILE_TOOLS:
        target = Path(tool_input.get("file_path") or tool_input.get("notebook_path"))
        root = find_root(target.parent)
    elif tool == "Bash":
        root = find_root(Path(payload["cwd"]))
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
        reason = check_bash(agent, tool_input.get("command", ""), root, config)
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
