"""Exercise the real installer using isolated homes and disposable checkouts."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PstackTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name) / "home"
        self.home.mkdir()
        self.env = {"HOME": str(self.home), "PATH": os.environ["PATH"]}
        self.oc = self.home / ".config/opencode"
        self.ag = self.home / ".gemini/config/plugins/pstack"
        self.project = Path(temp.name) / "other"
        self.project.mkdir()

    def cli(self, *args, root=ROOT, success=True):
        result = subprocess.run(
            [root / "bin/pstack", *args], cwd=self.project, env=self.env,
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_both_tools_follow_the_same_source_and_commands_still_work(self):
        self.cli("install")
        self.cli("install")
        self.cli("status")
        for path in (ROOT / "skills").glob("*/SKILL.md"):
            rel = path.relative_to(ROOT / "skills")
            self.assertTrue((self.oc / "skills/pstack" / rel).samefile(path))
            self.assertTrue((self.ag / "skills" / rel).samefile(path))
        self.assertTrue((self.oc / "AGENTS.md").samefile(self.ag / "rules/AGENTS.md"))
        for agent in ("poteto-agent.md", "comment-sicko.md"):
            self.assertTrue((self.oc / "agents" / agent).samefile(self.ag / "agents" / agent))
        command = self.oc / "commands/poteto-mode.md"
        self.assertIn("$ARGUMENTS", command.read_text())
        self.assertFalse((self.oc / "commands/principle-prove-it-works.md").exists())
        self.cli("uninstall")
        self.cli("uninstall")
        for path in (command, self.ag, self.oc / "skills/pstack", self.oc / "AGENTS.md"):
            self.assertFalse(os.path.lexists(path))

    def test_checkout_drift_is_visible_and_reinstall_prunes_retired_commands(self):
        copy = self.home / "release"
        (copy / "bin").mkdir(parents=True)
        shutil.copy2(ROOT / "bin/pstack", copy / "bin")
        for folder in ("agents", "rules"):
            shutil.copytree(ROOT / folder, copy / folder)
        shutil.copy2(ROOT / "plugin.json", copy)
        skill = copy / "skills/example/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("one")
        self.cli("install", root=copy)
        self.assertIn(str(copy), self.cli("status", success=False))
        skill.write_text("two")
        self.assertEqual((self.oc / "skills/pstack/example/SKILL.md").read_text(), "two")
        self.assertEqual((self.ag / "skills/example/SKILL.md").read_text(), "two")
        skill.parent.rename(copy / "skills/replacement")
        self.cli("install", root=copy)
        self.assertFalse((self.oc / "commands/example.md").exists())
        self.assertTrue((self.oc / "commands/replacement.md").exists())

    def test_preserves_user_rules_plugins_and_modified_commands(self):
        self.oc.mkdir(parents=True)
        rules = self.oc / "AGENTS.md"
        rules.write_text("Custom rules, no final newline")
        plugins = self.ag.parents[1] / "plugins.json"
        plugins.parent.mkdir(parents=True)
        plugins.write_text('{"entries":[{"path":"/other"}]}')
        self.cli("install")
        self.cli("install")
        self.assertEqual(rules.read_text().count("rules/AGENTS.md"), 1)
        command = self.oc / "commands/tdd.md"
        command.write_text("my override")
        self.cli("uninstall")
        self.assertEqual(command.read_text(), "my override")
        self.assertEqual(rules.read_text(), "Custom rules, no final newline")
        self.assertEqual(plugins.read_text(), '{"entries":[{"path":"/other"}]}')

    def test_collision_is_detected_before_writing_anything(self):
        self.ag.parent.mkdir(parents=True)
        self.ag.symlink_to(self.home / "unrelated")
        self.cli("install", success=False)
        self.assertFalse(self.oc.exists())
        self.assertEqual(self.ag.readlink(), self.home / "unrelated")
        self.cli("uninstall")
        self.assertTrue(self.ag.is_symlink())

    def test_project_install_rejects_invisible_external_plugin_before_writing(self):
        args = ("--scope", "project", "--project", str(self.project))
        self.assertIn("inside the project", self.cli("install", *args, success=False))
        self.assertEqual(list(self.project.iterdir()), [])
        self.cli("install", *args, "--harness", "opencode")
        self.assertTrue((self.project / ".opencode/skills/pstack").samefile(ROOT / "skills"))
        self.cli("uninstall", *args, "--harness", "opencode")

    def nested_checkout(self):
        source = self.project / ".pstack/repo"
        for folder in ("bin", "agents", "rules"):
            shutil.copytree(ROOT / folder, source / folder)
        shutil.copytree(ROOT / "skills/recall", source / "skills/recall")
        shutil.copy2(ROOT / "plugin.json", source)
        return source

    def test_project_install_and_preview_leave_global_settings_alone(self):
        source = self.nested_checkout()
        args = ("--scope", "project", "--project", str(self.project))
        self.cli("install", *args, "--dry-run", root=source)
        self.assertEqual(list(self.project.iterdir()), [self.project / ".pstack"])
        self.cli("install", *args, root=source)
        self.assertTrue((self.project / ".opencode/skills/pstack").samefile(source / "skills"))
        self.assertTrue((self.project / ".agents/plugins/pstack").samefile(source))
        self.assertFalse(self.oc.exists())
        self.assertFalse(self.ag.exists())
        self.cli("uninstall", *args, root=source)
        self.assertFalse(os.path.lexists(self.project / ".agents/plugins/pstack"))

    @unittest.skipUnless(shutil.which("agy"), "requires Antigravity CLI")
    def test_antigravity_discovers_a_trusted_workspace_plugin(self):
        source = self.nested_checkout()
        settings = self.home / ".gemini/antigravity-cli/settings.json"
        settings.parent.mkdir(parents=True)
        settings.write_text(json.dumps({"trustedWorkspaces": [str(self.project)]}))
        self.cli("install", "--scope", "project", "--project", str(self.project), root=source)
        agents = subprocess.check_output(
            ["agy", "agents"], cwd=self.project, env=self.env, text=True, timeout=30,
        ).splitlines()
        self.assertIn("poteto-agent", agents)
        self.assertIn("comment-sicko", agents)

    def test_remote_drift_and_fast_forward_without_switching_development_branches(self):
        def git(cwd, *args):
            return subprocess.check_output(
                ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
                cwd=cwd, env=self.env, text=True, stderr=subprocess.PIPE,
            ).strip()

        git(self.project, "init", "-b", "main")
        (self.project / "bin").mkdir()
        shutil.copy2(ROOT / "bin/pstack", self.project / "bin")
        for folder in ("agents", "rules"):
            shutil.copytree(ROOT / folder, self.project / folder)
        skill = self.project / "skills/first/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("before")
        git(self.project, "add", ".")
        git(self.project, "commit", "-m", "start")
        installed = self.home / "installed"
        git(self.project, "clone", str(self.project), str(installed))
        self.cli("install", root=installed)
        skill.write_text("after")
        git(self.project, "commit", "-am", "update skill")
        self.assertIn("differs", self.cli("status", "--remote", root=installed, success=False))
        git(installed, "switch", "-c", "experiment")
        self.cli("update", root=installed, success=False)
        self.assertEqual((self.ag / "skills/first/SKILL.md").read_text(), "before")
        git(installed, "switch", "main")
        self.cli("update", root=installed)
        self.cli("status", "--remote", root=installed)
        self.assertEqual((self.oc / "skills/pstack/first/SKILL.md").read_text(), "after")
        self.assertEqual((self.ag / "skills/first/SKILL.md").read_text(), "after")

    def test_agent_definitions_work_without_a_model_override(self):
        for name in ("poteto-agent", "comment-sicko"):
            with self.subTest(agent=name):
                fields = (ROOT / "agents" / f"{name}.md").read_text().split("---", 2)[1].splitlines()
                self.assertIn(f"name: {name}", fields)
                self.assertIn("mode: subagent", fields)
                self.assertFalse(any(field.startswith("model:") for field in fields))

    def test_skill_ids_match_both_loaders(self):
        for skill in (ROOT / "skills").iterdir():
            if skill.is_dir():
                with self.subTest(skill=skill.name):
                    self.assertRegex(skill.name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                    self.assertLessEqual(len(skill.name), 64)
                    header = (skill / "SKILL.md").read_text().split("---", 2)[1]
                    self.assertRegex(header, rf"(?m)^name: {re.escape(skill.name)}$")
                    self.assertRegex(header, r"(?m)^description: .+")

    def test_workflows_ask_for_nothing_only_cursor_has(self):
        # UPSTREAM.md says what to write instead when porting a change.
        cursor_only = re.compile(
            r"\.cursor\b|\bCursor's\b|AskQuestion|subagent_type|generalPurpose|run_in_background"
            r"|cloud_base_branch|agent-transcripts|create-skill\b|\bBugbot\b|\borigin pr\b")
        for folder in ("skills", "agents", "rules", "docs"):
            for source in (ROOT / folder).rglob("*.md"):
                if "make-bot-ui" not in source.parts and "node_modules" not in source.parts:
                    with self.subTest(source=source.relative_to(ROOT)):
                        self.assertEqual(cursor_only.findall(source.read_text()), [])

    def test_local_workflow_links_resolve(self):
        sources = [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]
        sources.extend((ROOT / "skills").glob("*/SKILL.md"))
        sources.extend((ROOT / "skills/poteto-mode/playbooks").glob("*.md"))
        for source in sources:
            for target in re.findall(r"\]\(([^#<>\s)]+)(?:#[^\s)]*)?\)", source.read_text()):
                if "://" not in target:
                    with self.subTest(source=source.relative_to(ROOT), target=target):
                        self.assertTrue((source.parent / target).exists())

    @unittest.skipUnless(shutil.which("agy"), "requires Antigravity CLI")
    def test_antigravity_discovers_both_agents(self):
        self.cli("install", "--harness", "antigravity")
        result = subprocess.run(
            [shutil.which("agy"), "agents"], cwd=self.project, text=True,
            env=self.env, capture_output=True, timeout=30, check=True,
        )
        self.assertIn("comment-sicko", result.stdout.splitlines())
        self.assertIn("poteto-agent", result.stdout.splitlines())

    @unittest.skipUnless(shutil.which("opencode"), "requires OpenCode CLI")
    def test_opencode_discovers_both_subagents(self):
        self.cli("install", "--harness", "opencode")
        result = subprocess.run(
            [shutil.which("opencode"), "--standalone", "debug", "agents"],
            cwd=self.project, text=True, capture_output=True, timeout=30, check=True,
            env=self.env,
        )
        agents = {a["id"]: a["mode"] for a in json.loads(result.stdout)}
        self.assertEqual(agents["poteto-agent"], "subagent")
        self.assertEqual(agents["comment-sicko"], "subagent")
