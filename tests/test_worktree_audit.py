"""Read recorded OpenCode and Antigravity sessions and audit real Git worktrees against them."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import time
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/poteto-mode/scripts"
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


class RecordedSessions(unittest.TestCase):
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

    def opencode_session(self, name, directory, calls, days_ago=0, **fields):
        updated = (time.time() - days_ago * DAY) * 1000
        self.sessions.append({
            "id": f"ses_{name}", "title": name, "projectID": "p",
            "location": {"directory": str(directory)},
            "time": {"created": updated, "updated": updated}, **fields,
        })
        self.sessions.sort(key=lambda row: -row["time"]["updated"])
        (self.home / "sessions.json").write_text(
            json.dumps({"data": self.sessions, "cursor": {"next": "end"}}))
        tools = [{"type": "tool", "name": "shell", "state": {
            "status": "completed", "input": given, "content": [{"type": "text", "text": output}],
            "metadata": {"exit": 1 if "FAILED" in output else 0},
        }} for given, output in calls]
        (self.home / f"ses_{name}.json").write_text(json.dumps({"messages": [
            {"type": "user", "text": f"Please fix {name}.", "time": {"created": updated}},
            {"type": "assistant", "content": [{"type": "text", "text": f"Fixing {name}."}, *tools]},
        ]}))

    def antigravity_session(self, name, workspace, calls, parent=""):
        app = self.home / ".gemini/antigravity-cli"
        log = app / "brain" / name / ".system_generated/logs/transcript_full.jsonl"
        log.parent.mkdir(parents=True)
        steps = [{"type": "USER_INPUT", "status": "DONE", "content": f"Please fix {name}."},
                 {"type": "PLANNER_RESPONSE", "status": "DONE", "content": f"Fixing {name}."}]
        for args, output in calls:
            steps.append({"type": "PLANNER_RESPONSE", "status": "DONE",
                          "tool_calls": [{"name": "run_command", "args": args}]})
            steps.append({"type": "GENERIC", "status": "DONE", "content": output,
                          "exit_code": 1 if "FAILED" in output else 0})
        log.write_text("".join(json.dumps(step) + "\n" for step in steps))
        with sqlite3.connect(app / "conversation_summaries.db") as db:
            db.execute("create table if not exists conversation_summaries"
                       " (conversation_id text, title text, workspace_uris text, parent_conversation_id text)")
            db.execute("insert into conversation_summaries values (?, ?, ?, ?)",
                       (name, name, json.dumps([workspace.as_uri()]), parent))
        db.close()

    def run_script(self, name, *args, success=True, **env):
        result = subprocess.run(
            [SCRIPTS / name, *args], cwd=self.repo, env=self.env | env,
            capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout


class SessionsTestCase(RecordedSessions):
    def test_list_covers_this_repository_in_both_tools_and_nothing_else(self):
        side = self.worktree("side")
        self.opencode_session("here", self.repo, [])
        self.opencode_session("old", self.repo, [], days_ago=40)
        self.opencode_session("helper", self.repo, [], parentID="ses_here")
        self.antigravity_session("beside", side / "src", [])
        self.antigravity_session("private", self.root / "repo-notes", [])
        self.antigravity_session("delegate", self.repo, [], parent="beside")
        listed = {line.split("\t")[1] for line in self.run_script("sessions", "list").splitlines()}
        self.assertEqual(listed, {"opencode:ses_here", "antigravity:beside"})

    def test_show_keeps_the_conversation_and_failures_but_not_successful_output(self):
        calls = [({"command": "make build"}, "built 900 files"), ({"command": "make test"}, "FAILED: no database")]
        self.opencode_session("one", self.repo, calls)
        self.antigravity_session("two", self.repo, calls)
        for session, name, current in (
                ("opencode:ses_one", "one", {"OPENCODE_SESSION_ID": "ses_one"}),
                ("antigravity:two", "two", {"ANTIGRAVITY_CONVERSATION_ID": "two"})):
            with self.subTest(session=session):
                shown = self.run_script("sessions", "show", session)
                for expected in (f"Please fix {name}.", f"Fixing {name}.", "make build", "make test", "no database"):
                    self.assertIn(expected, shown)
                self.assertNotIn("built 900 files", shown)
                self.assertEqual(self.run_script("sessions", "show", **current), shown)
        self.run_script("sessions", "show", success=False)
        self.run_script("sessions", "show", "antigravity:missing", success=False)

    def test_one_unreachable_tool_does_not_hide_the_other_or_look_empty(self):
        self.antigravity_session("mine", self.repo, [])
        (self.home / "broken").touch()
        (self.home / ".gemini/antigravity-cli/conversation_summaries.db").write_text("locked by a sandbox")
        self.assertIn("Please fix mine.", self.run_script("sessions", "show", "antigravity:mine"))
        self.assertEqual(self.run_script("sessions", "list", success=False), "")


class WorktreeAuditTestCase(RecordedSessions):
    def audit(self):
        header, *rows = [
            line.split("\t") for line in self.run_script("worktree-audit.sh").splitlines()
            if not line.startswith("#")]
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
        self.antigravity_session("one", self.repo, [({"Cwd": str(paths["agy-command"])}, "")])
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
