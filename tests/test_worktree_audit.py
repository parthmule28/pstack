"""Audit real Git worktrees against recorded OpenCode and Antigravity sessions."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import time
import unittest


AUDIT = Path(__file__).resolve().parents[1] / "skills/poteto-mode/scripts/worktree-audit.sh"
DAY = 86400

# Answers the two read-only calls the audit makes, from files the test writes.
OPENCODE = """#!/bin/sh
[ -f "$HOME/broken" ] && { echo "server unavailable" >&2; exit 1; }
case "$1 $2" in
"api get") case "$3" in *cursor=*) echo '{"data":[],"cursor":{}}' ;; *) cat "$HOME/sessions.json" ;; esac ;;
"session export") cat "$HOME/$3.json" ;;
*) exit 2 ;;
esac
"""


class WorktreeAuditTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "home"
        tools = self.home / "bin"
        tools.mkdir(parents=True)
        for name, body in (("opencode", OPENCODE), ("gh", "#!/bin/sh\nexit 1\n")):
            (tools / name).write_text(body)
            (tools / name).chmod(0o755)
        self.env = {"HOME": str(self.home), "PATH": f"{tools}:{os.environ['PATH']}"}
        self.sessions = []
        self.opencode_session("unrelated", self.root / "elsewhere", [])

        seed = self.root / "seed"
        seed.mkdir()
        self.git(seed, "init", "-q", "-b", "main")
        (seed / "tracked").write_text("before\n")
        self.git(seed, "add", ".")
        self.git(seed, "commit", "-qm", "start")
        self.repo = self.root / "repo"
        self.git(self.root, "clone", "-q", str(seed), str(self.repo))

    def git(self, cwd, *args):
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
            cwd=cwd, env=self.env, check=True, capture_output=True,
        )

    def worktree(self, name):
        path = self.root / name
        self.git(self.repo, "worktree", "add", "-q", "-b", name.replace(" ", "-"), str(path))
        return path

    def opencode_session(self, name, directory, calls, days_ago=0):
        updated = (time.time() - days_ago * DAY) * 1000
        self.sessions.append({
            "id": f"ses_{name}", "title": name, "projectID": "p",
            "location": {"directory": str(directory)},
            "time": {"created": updated, "updated": updated},
        })
        self.sessions.sort(key=lambda row: -row["time"]["updated"])
        (self.home / "sessions.json").write_text(
            json.dumps({"data": self.sessions, "cursor": {"next": "end"}}))
        (self.home / f"ses_{name}.json").write_text(json.dumps({"messages": [
            {"type": "user", "text": "go", "time": {"created": updated}},
            {"type": "assistant", "content": [
                {"type": "tool", "name": "shell",
                 "state": {"status": "completed", "input": given, "content": [{"type": "text", "text": output}]}}
                for given, output in calls
            ]},
        ]}))

    def antigravity_session(self, name, workspace, calls):
        app = self.home / ".gemini/antigravity-cli"
        log = app / "brain" / name / ".system_generated/logs/transcript_full.jsonl"
        log.parent.mkdir(parents=True)
        log.write_text("".join(
            json.dumps({"type": "PLANNER_RESPONSE", "tool_calls": [{"name": "run_command", "args": args}]}) + "\n"
            for args in calls
        ))
        with sqlite3.connect(app / "conversation_summaries.db") as db:
            db.execute("create table if not exists conversation_summaries"
                       " (conversation_id text, title text, workspace_uris text)")
            db.execute("insert into conversation_summaries values (?, ?, ?)",
                       (name, name, json.dumps([workspace.as_uri()])))
        db.close()

    def audit(self):
        result = subprocess.run(
            [AUDIT, self.repo], env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        header, *rows = [
            line.split("\t") for line in result.stdout.splitlines() if not line.startswith("#")]
        return {Path(row[-1]).name: dict(zip(header, row)) for row in rows}

    def buckets(self):
        return {name: row["BUCKET"] for name, row in self.audit().items()}

    def test_recent_sessions_in_either_tool_hold_a_merged_worktree(self):
        paths = {name: self.worktree(name) for name in (
            "idle", "idle-2", "absolute", "relative", "inside", "agy-command", "agy-workspace", "with space")}
        self.opencode_session("main", self.repo, [
            ({"command": f"git -C {paths['absolute']} status"}, ""),
            ({"path": "../relative/tracked"}, ""),
            ({"command": f"cd {paths['idle-2']} && ls"}, ""),
            ({"command": f"ls '{paths['with space']}'"}, ""),
        ])
        self.opencode_session("child", paths["inside"] / "src", [])
        self.antigravity_session("one", self.repo, [{"Cwd": str(paths["agy-command"])}])
        self.antigravity_session("two", paths["agy-workspace"], [])
        rows = self.audit()
        self.assertEqual(rows["idle"]["BUCKET"], "safe")
        for name in set(paths) - {"idle"}:
            with self.subTest(worktree=name):
                self.assertEqual(rows[name]["BUCKET"], "verify-recent-chat")
        self.assertIn("opencode:ses_main", rows["absolute"]["LAST_CHAT"])
        self.assertIn("antigravity:two", rows["agy-workspace"]["LAST_CHAT"])

    def test_old_sessions_and_listings_do_not_count_as_use(self):
        old, listed = self.worktree("old"), self.worktree("listed")
        self.opencode_session("past", old, [], days_ago=9)
        self.opencode_session("audit", self.repo, [({"command": "git worktree list"}, str(listed))])
        self.assertEqual(self.buckets(), {"old": "safe", "listed": "safe"})

    def test_unreadable_sessions_never_count_as_idle(self):
        self.worktree("unknown")
        (self.home / "broken").touch()
        self.assertEqual(self.buckets(), {"unknown": "verify-recent-chat"})

    def test_worktree_git_cannot_read_is_held(self):
        (self.worktree("stranded") / "research.md").write_text("only copy\n")
        self.repo = self.repo.rename(self.root / "moved")
        self.assertEqual(self.buckets(), {"stranded": "hold-unreadable"})

    def test_work_that_removal_would_destroy_is_held(self):
        (self.worktree("edited") / "tracked").write_text("after\n")
        (self.worktree("untracked") / "research.md").write_text("only copy\n")
        self.git(self.repo, "config", "status.showUntrackedFiles", "no")
        self.git(self.repo, "worktree", "lock", str(self.worktree("locked")))
        detached = self.worktree("detached")
        self.git(detached, "checkout", "-q", "--detach")
        self.git(detached, "commit", "-q", "--allow-empty", "-m", "on no branch")
        self.assertEqual(self.buckets(), {
            "edited": "hold-wip",
            "untracked": "hold-untracked",
            "locked": "hold-locked",
            "detached": "hold-commits",
        })


if __name__ == "__main__":
    unittest.main()
