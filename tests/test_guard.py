"""Runs guard.py as Claude Code would: hook JSON on stdin, in a real git repo."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "plugins/xp-team/hooks/guard.py"
TEMPLATE = ROOT / "plugins/xp-team/templates/team-config.json"

QA, BE, TL, PO = "qa-engineer", "backend-engineer", "tech-lead", "product-owner"
SEC = "secops-engineer"
DISPATCHER = None  # main session: no agent_type


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class GuardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.repo)
        git(self.repo, "init", "-q", "-b", "main")
        (self.repo / ".team").mkdir()
        shutil.copy(TEMPLATE, self.repo / ".team/config.json")
        (self.repo / "flags").mkdir()
        (self.repo / "flags/flags.json").write_text('{"new-checkout": {"enabled": false}}\n')

    def run_guard(self, agent: str | None, tool: str, tool_input: dict, cwd: Path | None = None) -> subprocess.CompletedProcess:
        payload = {
            "hook_event_name": "PreToolUse",
            "cwd": str(cwd or self.repo),
            "tool_name": tool,
            "tool_input": tool_input,
        }
        if agent:
            payload["agent_type"] = agent
        return subprocess.run(
            [sys.executable, str(GUARD)], input=json.dumps(payload), capture_output=True, text=True
        )

    def decision(self, agent: str | None, tool: str, tool_input: dict, cwd: Path | None = None) -> str:
        result = self.run_guard(agent, tool, tool_input, cwd)
        self.assertEqual(result.returncode, 0, result.stderr)
        if not result.stdout.strip():
            return "allow"
        return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"]

    def check(self, cases: list[tuple[str, str | None, str, dict, str]]) -> None:
        for name, agent, tool, tool_input, want in cases:
            with self.subTest(name):
                self.assertEqual(self.decision(agent, tool, tool_input), want)

    def path(self, rel: str) -> str:
        return str(self.repo / rel)

    def test_only_qa_writes_acceptance_tests(self) -> None:
        test_file = self.path("acceptance/task-1/checkout.test.ts")
        self.check([
            ("qa writes", QA, "Write", {"file_path": test_file, "content": "x"}, "allow"),
            ("qa edits", QA, "Edit", {"file_path": test_file, "old_string": "a", "new_string": "b"}, "allow"),
            ("backend writes", BE, "Write", {"file_path": test_file, "content": "x"}, "deny"),
            ("backend edits", BE, "Edit", {"file_path": test_file, "old_string": "a", "new_string": "b"}, "deny"),
            ("tech lead edits", TL, "Edit", {"file_path": test_file, "old_string": "a", "new_string": "b"}, "deny"),
            ("dispatcher writes", DISPATCHER, "Write", {"file_path": test_file, "content": "x"}, "deny"),
            ("backend removes pending mark", BE, "Bash", {"command": "rm acceptance/task-1/PENDING"}, "deny"),
            ("backend sed -i", BE, "Bash", {"command": "sed -i '' 's/a/b/' acceptance/task-1/checkout.test.ts"}, "deny"),
            ("backend redirects", BE, "Bash", {"command": "echo x > acceptance/task-1/checkout.test.ts"}, "deny"),
            ("backend git checkout", BE, "Bash", {"command": "git checkout main -- acceptance/"}, "deny"),
            ("backend runs tests", BE, "Bash", {"command": "node --test acceptance/"}, "allow"),
            ("backend reads", BE, "Bash", {"command": "cat acceptance/task-1/checkout.test.ts"}, "allow"),
            ("qa removes pending mark", QA, "Bash", {"command": "git rm acceptance/task-1/PENDING"}, "allow"),
        ])

    def test_writes_outside_the_repo_are_not_acceptance_or_flag_writes(self) -> None:
        scratch = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, scratch)
        self.check([
            ("scratch pending mark", TL, "Bash", {"command": f"rm {scratch}/acceptance/task-1/PENDING"}, "allow"),
            ("scratch copy cleanup", BE, "Bash", {"command": f"rm -rf '{scratch}/acceptance' && cat acceptance/task-1/x"}, "allow"),
            ("scratch flag file", DISPATCHER, "Bash", {"command": f"sed -i '' 's/false/true/' {scratch}/flags/flags.json"}, "allow"),
            ("absolute path inside repo", BE, "Bash", {"command": f"rm {self.path('acceptance/task-1/PENDING')}"}, "deny"),
            ("scratch read, repo write", BE, "Bash", {"command": f"cat {scratch}/x > acceptance/task-1/x"}, "deny"),
        ])

    def test_no_agent_turns_a_flag_on(self) -> None:
        flags = self.path("flags/flags.json")
        self.check([
            ("edit to on", TL, "Edit", {"file_path": flags, "old_string": '"enabled": false', "new_string": '"enabled": true'}, "deny"),
            ("dispatcher edit to on", DISPATCHER, "Edit", {"file_path": flags, "old_string": '"enabled": false', "new_string": '"enabled":true'}, "deny"),
            ("write with a flag on", TL, "Write", {"file_path": flags, "content": '{"new-checkout": {"enabled": true}}'}, "deny"),
            ("write a new flag off", TL, "Write", {"file_path": flags, "content": '{"new-checkout": {"enabled": false}, "b": {"enabled": false}}'}, "allow"),
            ("edit unrelated field", TL, "Edit", {"file_path": flags, "old_string": '"new-checkout"', "new_string": '"checkout-v2"'}, "allow"),
            ("bash rewrites flag file", DISPATCHER, "Bash", {"command": "sed -i '' 's/false/true/' flags/flags.json"}, "deny"),
            ("bash reads flag file", DISPATCHER, "Bash", {"command": "cat flags/flags.json"}, "allow"),
        ])

    def test_human_only_commands_from_config(self) -> None:
        config = json.loads((self.repo / ".team/config.json").read_text())
        config["human_only_commands"].append("flagctl enable")
        (self.repo / ".team/config.json").write_text(json.dumps(config))
        self.check([
            ("enable command", DISPATCHER, "Bash", {"command": "flagctl enable new-checkout"}, "deny"),
            ("list command", DISPATCHER, "Bash", {"command": "flagctl list"}, "allow"),
            ("merge script", DISPATCHER, "Bash", {"command": "scripts/merge-pr task/0007-checkout"}, "deny"),
            ("merge script via bash", BE, "Bash", {"command": "bash ./scripts/merge-pr task/1"}, "deny"),
        ])

    def test_no_agent_changes_main(self) -> None:
        self.check([
            ("commit on main", DISPATCHER, "Bash", {"command": "git commit -m 'x'"}, "deny"),
            ("merge into main", DISPATCHER, "Bash", {"command": "git merge --no-ff task/1"}, "deny"),
            ("rebase main", DISPATCHER, "Bash", {"command": "git rebase task/1"}, "deny"),
            ("reset main", BE, "Bash", {"command": "git reset --hard HEAD~1"}, "deny"),
            ("cherry-pick onto main", DISPATCHER, "Bash", {"command": "git add -A && git cherry-pick abc"}, "deny"),
            ("move main ref", BE, "Bash", {"command": "git branch -f main task/1"}, "deny"),
            ("update main ref", BE, "Bash", {"command": "git update-ref refs/heads/main abc"}, "deny"),
            ("read log on main", DISPATCHER, "Bash", {"command": "git log --oneline main"}, "allow"),
            ("create a branch from main", DISPATCHER, "Bash", {"command": "git worktree add -b task/1 ../wt main"}, "allow"),
        ])

    def test_agents_commit_on_their_own_branch(self) -> None:
        git(self.repo, "checkout", "-q", "-b", "task/1")
        self.check([
            ("commit", BE, "Bash", {"command": "git commit -m 'Add checkout'"}, "allow"),
            ("rebase on main", BE, "Bash", {"command": "git rebase main"}, "allow"),
            ("move main ref still denied", BE, "Bash", {"command": "git branch -f main HEAD"}, "deny"),
        ])

    def test_no_agent_approves_or_merges_a_gate_pr(self) -> None:
        self.check([
            ("approve pr", TL, "Bash", {"command": "gh pr review 3 --approve"}, "deny"),
            ("approve pr short flag", TL, "Bash", {"command": "gh pr review 3 -a"}, "deny"),
            ("approve via api", DISPATCHER, "Bash", {"command": "gh api repos/o/r/pulls/3/reviews -f event=APPROVE"}, "deny"),
            ("merge pr", DISPATCHER, "Bash", {"command": "gh pr merge 3 --squash"}, "deny"),
            ("merge via api", BE, "Bash", {"command": "gh api -X PUT repos/o/r/pulls/3/merge"}, "deny"),
            ("review comment is fine", TL, "Bash", {"command": "gh pr review 3 --comment -b 'needs work'"}, "allow"),
            ("open pr is fine", BE, "Bash", {"command": "gh pr create --title 'Task 1' --body x"}, "allow"),
            ("view pr is fine", DISPATCHER, "Bash", {"command": "gh pr view 3 --json reviews"}, "allow"),
        ])

    def test_no_agent_moves_a_card_to_approved(self) -> None:
        self.check([
            ("add label", DISPATCHER, "Bash", {"command": "gh issue edit 42 -R o/r --remove-label col:new --add-label col:approved"}, "deny"),
            ("create approved", PO, "Bash", {"command": "gh issue create --title x --label xp-team --label col:approved"}, "deny"),
            ("label via api", DISPATCHER, "Bash", {"command": "gh api repos/o/r/issues/42/labels -f 'labels[]=col:approved'"}, "deny"),
            ("listing approved is fine", DISPATCHER, "Bash", {"command": "gh issue list --label xp-team --label col:approved --json number"}, "allow"),
            ("promote after merge is fine", DISPATCHER, "Bash", {"command": "gh issue edit 43 --remove-label col:approved --add-label col:ready"}, "allow"),
        ])

    def test_approved_label_follows_the_teams_column_names(self) -> None:
        config = json.loads((self.repo / ".team/config.json").read_text())
        config["board"] = {"adapter": "github-issues", "columns": {"approved": "status: ready for dev"}}
        (self.repo / ".team/config.json").write_text(json.dumps(config))
        self.check([
            ("mapped name", DISPATCHER, "Bash", {"command": "gh issue edit 42 --add-label 'status: ready for dev'"}, "deny"),
        ])

    def test_every_slice_role_can_update_board_cards(self) -> None:
        card = self.path(".team/board/0007-checkout.md")
        self.check([
            (role, role, "Edit", {"file_path": card, "old_string": "a", "new_string": "b"}, "allow")
            for role in (PO, TL, QA, BE, SEC)
        ])

    def test_no_push_to_main(self) -> None:
        self.check([
            ("push main", BE, "Bash", {"command": "git push origin main"}, "deny"),
            ("push HEAD:main", BE, "Bash", {"command": "git push -u origin HEAD:main"}, "deny"),
            ("force push main", DISPATCHER, "Bash", {"command": "git push --force origin main"}, "deny"),
            ("bare push on main", DISPATCHER, "Bash", {"command": "git push"}, "deny"),
            ("push in a chain", BE, "Bash", {"command": "git commit -m x && git push origin main"}, "deny"),
            ("push feature branch", BE, "Bash", {"command": "git push -u origin task-1-checkout"}, "allow"),
            ("branch named main-ish", BE, "Bash", {"command": "git push origin maintenance-fix"}, "allow"),
        ])

    def test_bare_push_on_feature_branch_is_allowed(self) -> None:
        git(self.repo, "checkout", "-q", "-b", "task-1")
        self.assertEqual(self.decision(BE, "Bash", {"command": "git push"}), "allow")

    def test_roles_write_only_their_paths(self) -> None:
        self.check([
            ("backend writes server code", BE, "Write", {"file_path": self.path("src/checkout/service.ts"), "content": "x"}, "allow"),
            ("backend writes its ledger", BE, "Write", {"file_path": self.path(".team/ledger/task-1.md"), "content": "x"}, "allow"),
            ("backend writes ci", BE, "Write", {"file_path": self.path(".github/workflows/ci.yml"), "content": "x"}, "deny"),
            ("qa writes server code", QA, "Edit", {"file_path": self.path("src/checkout/service.ts"), "old_string": "a", "new_string": "b"}, "deny"),
            ("po writes code", PO, "Write", {"file_path": self.path("src/x.ts"), "content": "x"}, "deny"),
            ("secops writes the threat model", SEC, "Write", {"file_path": self.path("docs/security/threat-model.md"), "content": "x"}, "allow"),
            ("secops writes code", SEC, "Edit", {"file_path": self.path("src/x.ts"), "old_string": "a", "new_string": "b"}, "deny"),
            ("secops writes ci", SEC, "Write", {"file_path": self.path(".github/workflows/ci.yml"), "content": "x"}, "deny"),
            ("po writes product docs", PO, "Write", {"file_path": self.path("docs/product/vision.md"), "content": "x"}, "allow"),
            ("tech lead writes anywhere else", TL, "Write", {"file_path": self.path(".github/workflows/ci.yml"), "content": "x"}, "allow"),
            ("unlisted agent is not path-limited", "Explore", "Write", {"file_path": self.path("notes.md"), "content": "x"}, "allow"),
            ("dispatcher writes code", DISPATCHER, "Write", {"file_path": self.path("src/x.ts"), "content": "x"}, "allow"),
            ("notebook path field", QA, "NotebookEdit", {"notebook_path": self.path("src/a.ipynb"), "new_source": "x"}, "deny"),
        ])

    def test_paths_resolve_inside_a_worktree(self) -> None:
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
        worktree = self.repo / ".claude/worktrees/task-1"
        git(self.repo, "worktree", "add", "-q", "-b", "task-1", str(worktree))
        cases = [
            ("backend in worktree", BE, {"file_path": str(worktree / "src/a.ts"), "content": "x"}, "allow"),
            ("backend acceptance in worktree", BE, {"file_path": str(worktree / "acceptance/t/a.test.ts"), "content": "x"}, "deny"),
        ]
        for name, agent, tool_input, want in cases:
            with self.subTest(name):
                self.assertEqual(self.decision(agent, "Write", tool_input, cwd=worktree), want)

    def test_bash_follows_cd_and_git_c_into_a_worktree(self) -> None:
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
        worktree = self.repo / ".claude/worktrees/task-1"
        git(self.repo, "worktree", "add", "-q", "-b", "task/1", str(worktree))
        self.check([
            ("cd then commit", BE, "Bash", {"command": f"cd {worktree} && git commit -m x"}, "allow"),
            ("quoted cd then commit", BE, "Bash", {"command": f"cd '{worktree}' && git add -A && git commit -m x"}, "allow"),
            ("git -C commit", BE, "Bash", {"command": f"git -C {worktree} commit -m x"}, "allow"),
            ("cd then push main", BE, "Bash", {"command": f"cd {worktree} && git push origin main"}, "deny"),
            ("cd then acceptance write", BE, "Bash", {"command": f"cd {worktree} && rm acceptance/t/PENDING"}, "deny"),
            ("commit in main checkout", BE, "Bash", {"command": f"cd {self.repo} && git commit -m x"}, "deny"),
            ("cd worktree then git -C main", BE, "Bash", {"command": f"cd {worktree} && git -C {self.repo} commit -m x"}, "deny"),
            ("cd worktree then cd main", BE, "Bash", {"command": f"cd {worktree} && cd {self.repo} && git commit -m x"}, "deny"),
        ])

    def test_plugin_scoped_agent_names_get_their_role_rules(self) -> None:
        self.check([
            ("scoped backend writes acceptance", "xp-team:backend-engineer", "Write", {"file_path": self.path("acceptance/t/a.test.ts"), "content": "x"}, "deny"),
            ("scoped qa writes acceptance", "xp-team:qa-engineer", "Write", {"file_path": self.path("acceptance/t/a.test.ts"), "content": "x"}, "allow"),
            ("scoped po writes code", "xp-team:product-owner", "Write", {"file_path": self.path("src/x.ts"), "content": "x"}, "deny"),
        ])

    def test_team_role_missing_from_role_paths_writes_nothing(self) -> None:
        # A repo set up before a role joined has no role_paths entry for it.
        config_path = self.repo / ".team/config.json"
        config = json.loads(config_path.read_text())
        del config["role_paths"][SEC]
        config_path.write_text(json.dumps(config))
        self.check([
            ("unconfigured secops writes code", SEC, "Write", {"file_path": self.path("src/x.ts"), "content": "x"}, "deny"),
            ("scoped unconfigured secops", "xp-team:secops-engineer", "Write", {"file_path": self.path("docs/security/t.md"), "content": "x"}, "deny"),
            ("other agents stay unlimited", "Explore", "Write", {"file_path": self.path("notes.md"), "content": "x"}, "allow"),
        ])

    def test_repo_without_config_is_left_alone(self) -> None:
        (self.repo / ".team/config.json").unlink()
        self.check([
            ("push main", BE, "Bash", {"command": "git push origin main"}, "allow"),
            ("acceptance write", BE, "Write", {"file_path": self.path("acceptance/a.test.ts"), "content": "x"}, "allow"),
        ])

    def test_broken_config_fails_closed(self) -> None:
        (self.repo / ".team/config.json").write_text("{not json")
        result = self.run_guard(BE, "Bash", {"command": "ls"})
        self.assertEqual(result.returncode, 2, "exit 2 blocks the call")


class HooksConfigTest(unittest.TestCase):
    def test_guard_blocks_on_failure_and_covers_write_tools(self) -> None:
        config = json.loads((ROOT / "plugins/xp-team/hooks/hooks.json").read_text())
        for entry in config["hooks"]["PreToolUse"]:
            self.assertEqual(set(entry["matcher"].split("|")), {"Bash", "Write", "Edit", "NotebookEdit"})
            for hook in entry["hooks"]:
                self.assertEqual(hook["onFailure"], "block", "a timed-out guard must not let the call through")


class BotIdentityTest(unittest.TestCase):
    def run_hook(self, project: Path) -> str:
        env_file = project / "env"
        env_file.write_text("")
        subprocess.run(
            ["sh", str(ROOT / "plugins/xp-team/hooks/bot-identity.sh")],
            env={"CLAUDE_PROJECT_DIR": str(project), "CLAUDE_ENV_FILE": str(env_file), "PATH": "/usr/bin:/bin"},
            check=True,
        )
        return env_file.read_text()

    def test_sets_bot_identity_only_in_team_repos(self) -> None:
        project = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, project)
        self.assertEqual(self.run_hook(project), "")
        (project / ".team").mkdir()
        (project / ".team/config.json").write_text("{}")
        self.assertIn('GIT_AUTHOR_NAME="xp-team-bot"', self.run_hook(project))


if __name__ == "__main__":
    unittest.main()
