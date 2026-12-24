#!/usr/bin/env python3
"""Tests for pstack harness builder and live CLI manager."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BUILD_SCRIPT = REPO_ROOT / "scripts" / "build_harnesses.py"
CLI = REPO_ROOT / "bin" / "pstack"


class PstackTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()
        self.config_dir = Path(self.tmp.name) / "config"
        self.project = Path(self.tmp.name) / "project"
        self.project.mkdir()
        self.env = os.environ.copy()
        self.env["HOME"] = str(self.home)
        self.env["PSTACK_CONFIG_DIR"] = str(self.config_dir)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CLI), *args],
            cwd=REPO_ROOT,
            env=self.env,
            text=True,
            capture_output=True,
        )

    def test_build_check_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(BUILD_SCRIPT), "--check"],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("harness/ is up to date", proc.stdout)

    def test_agent_definitions_work_without_a_model_override(self) -> None:
        for name in ("poteto-agent", "comment-sicko"):
            with self.subTest(agent=name):
                definition = (REPO_ROOT / "agents" / f"{name}.md").read_text()
                fields = definition.split("---", 2)[1].splitlines()
                self.assertIn(f"name: {name}", fields)
                self.assertIn("mode: subagent", fields)
                self.assertFalse(any(field.startswith("model:") for field in fields))

    @unittest.skipUnless(shutil.which("agy"), "requires Antigravity CLI")
    def test_antigravity_discovers_both_agents(self) -> None:
        plugin = self.home / ".gemini/config/plugins/pstack"
        plugin.parent.mkdir(parents=True)
        plugin.symlink_to(REPO_ROOT)
        result = subprocess.run(
            [shutil.which("agy"), "agents"], cwd=self.project, text=True,
            env={"HOME": str(self.home), "PATH": os.environ["PATH"]},
            capture_output=True, timeout=30, check=True,
        )
        self.assertIn("comment-sicko", result.stdout.splitlines())
        self.assertIn("poteto-agent", result.stdout.splitlines())

    @unittest.skipUnless(shutil.which("opencode"), "requires OpenCode CLI")
    def test_opencode_discovers_both_subagents(self) -> None:
        config = self.home / ".config/opencode"
        config.mkdir(parents=True)
        (config / "agents").symlink_to(REPO_ROOT / "agents")
        result = subprocess.run(
            [shutil.which("opencode"), "--standalone", "debug", "agents"],
            cwd=self.project, text=True, capture_output=True, timeout=30, check=True,
            env={"HOME": str(self.home), "PATH": os.environ["PATH"]},
        )
        agents = {a["id"]: a["mode"] for a in json.loads(result.stdout)}
        self.assertEqual(agents["poteto-agent"], "subagent")
        self.assertEqual(agents["comment-sicko"], "subagent")

    def test_build_check_catches_drift(self) -> None:
        target = REPO_ROOT / "harness" / "README.md"
        original = target.read_text(encoding="utf-8")
        try:
            target.write_text(original + "\n# drift\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(BUILD_SCRIPT), "--check"],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("harness/README.md", proc.stdout)
        finally:
            target.write_text(original, encoding="utf-8")

    def test_antigravity_plugins_json_non_destructive_merge_and_uninstall(self) -> None:
        plugins_json = self.home / ".gemini" / "config" / "plugins.json"
        plugins_json.parent.mkdir(parents=True)
        plugins_json.write_text(
            json.dumps(
                {
                    "entries": [{"path": "/tmp/custom-other-plugins"}],
                    "extraKey": "keep-me",
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        res = self.run_cli("install", "--harness", "antigravity", "--scope", "user")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        data = json.loads(plugins_json.read_text(encoding="utf-8"))
        self.assertEqual(data["extraKey"], "keep-me")
        self.assertEqual(len(data["entries"]), 2)
        self.assertEqual(data["entries"][0]["path"], "/tmp/custom-other-plugins")
        self.assertEqual(
            Path(data["entries"][1]["path"]).resolve(),
            (REPO_ROOT / "harness" / "antigravity").resolve(),
        )

        # Idempotent re-install should not duplicate
        res2 = self.run_cli("install", "--harness", "antigravity", "--scope", "user")
        self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        data2 = json.loads(plugins_json.read_text(encoding="utf-8"))
        self.assertEqual(len(data2["entries"]), 2)

        # Uninstall removes only pstack entry
        res_un = self.run_cli("uninstall", "--harness", "antigravity", "--scope", "user")
        self.assertEqual(res_un.returncode, 0, res_un.stdout + res_un.stderr)
        data3 = json.loads(plugins_json.read_text(encoding="utf-8"))
        self.assertEqual(data3["entries"], [{"path": "/tmp/custom-other-plugins"}])

    def test_symlink_install_preserves_user_files_and_uninstall_cleans_only_ours(self) -> None:
        user_skill = self.home / ".claude" / "skills" / "my-custom-skill"
        user_skill.mkdir(parents=True)
        (user_skill / "SKILL.md").write_text("# custom\n", encoding="utf-8")

        # Pre-existing non-symlink colliding skill should be skipped without --force
        colliding = self.home / ".claude" / "skills" / "tdd"
        colliding.mkdir(parents=True)
        (colliding / "SKILL.md").write_text("# user tdd\n", encoding="utf-8")

        res = self.run_cli("install", "--harness", "claude-code", "--scope", "user")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        # User custom skill untouched, colliding non-symlink untouched, poteto-mode linked
        self.assertTrue(user_skill.is_dir() and not user_skill.is_symlink())
        self.assertTrue(colliding.is_dir() and not colliding.is_symlink())
        poteto_link = self.home / ".claude" / "skills" / "poteto-mode"
        self.assertTrue(poteto_link.is_symlink())
        self.assertEqual(
            poteto_link.resolve(),
            (REPO_ROOT / "harness" / "claude-code" / "skills" / "poteto-mode").resolve(),
        )
        share_link = self.home / ".local" / "share" / "pstack" / "claude-code"
        self.assertTrue(share_link.is_symlink())

        # Status and update --no-pull both succeed
        status_res = self.run_cli("status")
        self.assertEqual(status_res.returncode, 0, status_res.stdout + status_res.stderr)
        self.assertIn("claude-code", status_res.stdout)

        update_res = self.run_cli("update", "--no-pull")
        self.assertEqual(update_res.returncode, 0, update_res.stdout + update_res.stderr)

        # Uninstall removes managed links, preserves custom and colliding user skills
        un_res = self.run_cli("uninstall", "--harness", "claude-code", "--scope", "user")
        self.assertEqual(un_res.returncode, 0, un_res.stdout + un_res.stderr)
        self.assertFalse(poteto_link.exists() or poteto_link.is_symlink())
        self.assertFalse(share_link.exists() or share_link.is_symlink())
        self.assertTrue(user_skill.is_dir())
        self.assertTrue(colliding.is_dir())

    def test_opencode_full_install_and_uninstall_and_project_init(self) -> None:
        agents_md = self.home / ".config" / "opencode" / "AGENTS.md"
        agents_md.parent.mkdir(parents=True)
        agents_md.write_text("# My custom OpenCode rules\n\nKeep tests fast.\n", encoding="utf-8")

        res = self.run_cli("install", "--harness", "opencode", "--scope", "user")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        oc_skill = self.home / ".config" / "opencode" / "skills" / "team-workflow"
        self.assertTrue(oc_skill.is_symlink())
        self.assertEqual(
            oc_skill.resolve(),
            (REPO_ROOT / "harness" / "opencode" / "skills" / "team-workflow").resolve(),
        )

        poteto_agent = self.home / ".config" / "opencode" / "agents" / "poteto-agent.md"
        comment_agent = self.home / ".config" / "opencode" / "agents" / "comment-sicko.md"
        self.assertTrue(poteto_agent.is_symlink())
        self.assertTrue(comment_agent.is_symlink())
        agent_text = poteto_agent.read_text(encoding="utf-8")
        self.assertIn("mode: subagent", agent_text)
        self.assertNotIn("is_background:", agent_text)
        self.assertNotIn("model: inherit-parent", agent_text)

        cmd_poteto = self.home / ".config" / "opencode" / "commands" / "poteto-mode.md"
        cmd_team = self.home / ".config" / "opencode" / "commands" / "team-workflow.md"
        self.assertTrue(cmd_poteto.is_symlink())
        self.assertTrue(cmd_team.is_symlink())
        self.assertIn("$ARGUMENTS", cmd_poteto.read_text(encoding="utf-8"))
        # principle-* skills should not generate noisy slash commands
        self.assertFalse((self.home / ".config" / "opencode" / "commands" / "principle-prove-it-works.md").exists())

        # AGENTS.md preserves custom text and adds marked block
        merged_md = agents_md.read_text(encoding="utf-8")
        self.assertIn("# My custom OpenCode rules", merged_md)
        self.assertIn("<!-- pstack:start -->", merged_md)
        self.assertIn("docs/harness/opencode.md", merged_md)

        # Re-install is idempotent on AGENTS.md
        res2 = self.run_cli("install", "--harness", "opencode", "--scope", "user")
        self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        self.assertEqual(agents_md.read_text(encoding="utf-8"), merged_md)

        # Uninstall cleans managed links and restores AGENTS.md custom content
        un_res = self.run_cli("uninstall", "--harness", "opencode", "--scope", "user")
        self.assertEqual(un_res.returncode, 0, un_res.stdout + un_res.stderr)
        self.assertFalse(oc_skill.exists() or oc_skill.is_symlink())
        self.assertFalse(poteto_agent.exists() or poteto_agent.is_symlink())
        self.assertFalse(cmd_poteto.exists() or cmd_poteto.is_symlink())
        restored = agents_md.read_text(encoding="utf-8")
        self.assertIn("# My custom OpenCode rules", restored)
        self.assertNotIn("<!-- pstack:start -->", restored)

        init_res = self.run_cli(
            "init-project",
            str(self.project),
            "--repo",
            "parthmule28/demo-app",
            "--teammate",
            "alexdev",
        )
        self.assertEqual(init_res.returncode, 0, init_res.stdout + init_res.stderr)

        team_json = json.loads((self.project / ".pstack" / "team.json").read_text(encoding="utf-8"))
        self.assertEqual(team_json["repo"], "parthmule28/demo-app")
        self.assertEqual(team_json["projectOwner"], "parthmule28")
        self.assertIn("alexdev", team_json["teammates"])
        self.assertTrue((self.project / "AGENTS.md").is_file())
        self.assertTrue((self.project / ".github" / "PULL_REQUEST_TEMPLATE.md").is_file())
        self.assertTrue((self.project / ".github" / "ISSUE_TEMPLATE" / "task.yml").is_file())


if __name__ == "__main__":
    unittest.main()
