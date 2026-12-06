#!/usr/bin/env python3
"""Generate and validate self-contained harness trees for pstack."""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import shutil
import stat
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
AGENTS_DIR = ROOT / "agents"
GUIDE_DIR = ROOT / "docs" / "guide"
HARNESS_DIR = ROOT / "harness"
GITHUB_BASE = "https://github.com/parthmule28/pstack"
BUILD_CMD = "python3 scripts/build_harnesses.py"

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"^---\n([\s\S]*?)\n---")
NAME_LINE_RE = re.compile(r"^name:(.*)$", re.MULTILINE)
H1_RE = re.compile(r"^(# .*)\n+", re.MULTILINE)
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
URI_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")

TERMS: list[tuple[str, re.Pattern[str]]] = [
    ("`Task`", re.compile(r"`Task`|\bTask (?:tool|subagent|call)")),
    ("`AskQuestion`", re.compile(r"AskQuestion")),
    ("todolist", re.compile(r"\btodo ?list\b", re.IGNORECASE)),
    ("generalPurpose", re.compile(r"generalPurpose")),
    ("poteto-agent", re.compile(r"poteto-agent")),
    ("comment-sicko", re.compile(r"comment-sicko")),
    ("`readonly: true`", re.compile(r"readonly: (?:true|false)|readonly/Ask")),
    ('`environment: "cloud"`', re.compile(r'environment: "(?:cloud|local)"')),
    ("cloud_base_branch", re.compile(r"cloud_base_branch")),
    ("`run_in_background: true`", re.compile(r"run_in_background")),
    ("`resume`", re.compile(r"`resume`")),
    ("`file_attachments`", re.compile(r"file_attachments")),
    ("claude-", re.compile(r"\bclaude-[a-z]+-\d")),
    ("grok-", re.compile(r"\bgrok-\d")),
    ("gpt-", re.compile(r"\bgpt-\d")),
    ("gemini-", re.compile(r"\bgemini-\d")),
    ("inherit-parent", re.compile(r"inherit-parent")),
    ("pstack-models.mdc", re.compile(r"pstack-models\.mdc")),
    (".cursor/skills/", re.compile(r"\.cursor/skills")),
    ("~/.cursor/plugins/", re.compile(r"\.cursor/plugins|\.cursor-plugin")),
    (".cursor/rules/", re.compile(r"\.cursor/rules|always-applied rule")),
    ("agent-transcripts", re.compile(r"agent-transcripts|\.cursor/projects")),
    (
        "Cursor-only features",
        re.compile(
            r"Bugbot|Cursor [Aa]utomation|cursor\.(?:sh|com)/automations|[Cc]loud [Aa]gent|built-in PR tool"
        ),
    ),
]
ROUTE_KEY = "Run another pstack skill"

ADAPTERS = {
    "antigravity": "docs/harness/antigravity.md",
    "claude-code": "docs/harness/claude-code.md",
    "opencode": "docs/harness/opencode.md",
    "generic": "docs/harness/generic.md",
}

ANTIGRAVITY_BOOTSTRAP = """# pstack (Antigravity)

When a request uses `/poteto-mode`, `/setup-pstack`, `/team-workflow`, or any pstack skill:
1. Read `docs/harness/antigravity.md` inside this plugin once per session to map Cursor tool, subagent, model, and path names to Antigravity.
2. Check `~/.gemini/config/pstack-models.md` (or `.agents/rules/pstack-models.md` in the workspace) for configured per-role models; default to `inherit` if absent.
3. Keep tool usage grounded in Antigravity primitives (`invoke_subagent`, `ask_question`, `update_steps`, `read_file`, `run_command`).
"""

OPENCODE_BOOTSTRAP = """# pstack (OpenCode)

When a request uses `/poteto-mode`, `/setup-pstack`, `/team-workflow`, or any pstack skill or slash command:
1. Read `~/.local/share/pstack/opencode/docs/harness/opencode.md` once per session to map Cursor tool, subagent, model, and path names to OpenCode (`subagent`, `question`, `skill`, `shell`, `read`, `write`, `edit`, `patch`, `grep`, `glob`).
2. Check `~/.config/pstack/models.md` (or `.pstack/models.md` in the workspace) for per-role model overrides; default to `inherit-parent` (session model) when absent.
3. Custom subagents `poteto-agent` and `comment-sicko` are available via the `subagent` tool (`agent: "poteto-agent"` / `agent: "comment-sicko"`).
4. For multi-developer collaboration via GitHub Issues, Project boards, and PRs, follow `team-workflow` (`~/.local/share/pstack/opencode/docs/TEAM_WORKFLOW.md`).
"""

GENERIC_BOOTSTRAP = """# pstack (Portable Agent Harness)

This folder provides the portable pstack skill suite for Codex CLI, Gemini CLI, and Agent Skills harnesses:
1. Read `docs/harness/generic.md` (or `~/.local/share/pstack/generic/docs/harness/generic.md`) once per session before running pstack skills.
2. Check `~/.config/pstack/models.md` (or `.pstack/models.md`) for per-role model overrides; default to `inherit-parent` (session model) when absent.
3. For multi-developer collaboration via GitHub Issues, Project boards, and PRs, follow `docs/TEAM_WORKFLOW.md` and `skills/team-workflow/SKILL.md`.
"""

HARNESS_README = f"""# pstack generated harness trees

This directory is generated from `skills/`, `agents/`, `docs/guide/`, `docs/harness/`, `docs/TEAM_WORKFLOW.md`, `README.md`, `LICENSE`, and `plugin.json`. Do not edit files here by hand.

Targets:
- `antigravity/pstack/` — Antigravity plugin bundle (register `harness/antigravity` in `plugins.json`).
- `claude-code/` — Claude Code plugin bundle (skills, agents, adapter).
- `opencode/` — OpenCode v2 bundle (skills, custom subagents, slash commands, adapter, `AGENTS.md`).
- `generic/` — Portable bundle for Codex CLI, Gemini CLI, and `AGENTS.md` harnesses.

After editing source files, rebuild and verify:
```bash
{BUILD_CMD}
{BUILD_CMD} --check
```
"""


@dataclass
class FileEntry:
    """In-memory file content and executable bit."""

    data: bytes
    executable: bool = False


def walk_files(directory: Path) -> list[Path]:
    """Return all non-ignored files recursively under directory."""
    if not directory.exists():
        return []
    out: list[Path] = []
    for root, dirs, files in os.walk(directory):
        dirs[:] = sorted(d for d in dirs if d not in {".DS_Store", "node_modules", "__pycache__"})
        for name in sorted(files):
            if name == ".DS_Store" or name.endswith(".pyc"):
                continue
            out.append(Path(root) / name)
    return out


def read_entry(path: Path) -> FileEntry:
    """Read a file and its executable status."""
    mode = path.stat().st_mode
    return FileEntry(data=path.read_bytes(), executable=(mode & 0o111) != 0)


def validate_skills() -> tuple[list[str], dict[str, bool]]:
    """Validate skill names/frontmatter and adapter coverage across all three harnesses."""
    if not SKILLS_DIR.is_dir():
        raise SystemExit(f"Missing skills directory: {SKILLS_DIR}")

    skills = sorted(
        d.name for d in SKILLS_DIR.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()
    )
    skill_set = set(skills)
    problems: list[str] = []
    wrap_map: dict[str, bool] = {}
    users_by_key: dict[str, list[str]] = {}

    for skill in skills:
        others = [s for s in skills if s != skill]
        route_re = re.compile(
            rf"the \*\*(?P<bold>{'|'.join(map(re.escape, others))})\*\* skill|`/(?P<command>{'|'.join(map(re.escape, others))})`"
        ) if others else None

        uses_cursor_names: set[str] = set()
        skill_dir = SKILLS_DIR / skill
        for md_path in walk_files(skill_dir):
            if md_path.suffix != ".md":
                continue
            text = md_path.read_text(encoding="utf-8")
            for key, pattern in TERMS:
                if pattern.search(text):
                    uses_cursor_names.add(key)
            if route_re is not None:
                for line in text.splitlines():
                    for match in route_re.finditer(line):
                        target_skill = match.group("bold") or match.group("command")
                        if target_skill and f"(../{target_skill}/" not in line and target_skill in skill_set:
                            uses_cursor_names.add(ROUTE_KEY)

        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        has_h1 = bool(H1_RE.search(skill_md))
        if uses_cursor_names and not has_h1:
            problems.append(f"skills/{skill}/SKILL.md uses Cursor names but has no H1")
        wrap_map[skill] = bool(uses_cursor_names) and has_h1

        for key in uses_cursor_names:
            users_by_key.setdefault(key, []).append(skill)

        fm_match = FRONTMATTER_RE.match(skill_md)
        fm_text = fm_match.group(1) if fm_match else ""
        name_match = NAME_LINE_RE.search(fm_text)
        declared_name = name_match.group(1).strip().strip("\"'") if name_match else ""
        if declared_name != skill:
            problems.append(
                f"skills/{skill}/SKILL.md has name {declared_name!r}, expected folder name {skill!r}"
            )
        if not SKILL_NAME_RE.match(skill) or len(skill) > 64:
            problems.append(
                f"skills/{skill} must be lowercase alphanumeric/hyphenated and <= 64 chars"
            )

    for adapter_name, adapter_rel in ADAPTERS.items():
        adapter_path = ROOT / adapter_rel
        if not adapter_path.is_file():
            problems.append(f"Missing harness adapter: {adapter_rel}")
            continue
        adapter_text = adapter_path.read_text(encoding="utf-8")
        for key, using_skills in sorted(users_by_key.items()):
            if key not in adapter_text:
                problems.append(
                    f"{adapter_rel} ({adapter_name}) has no row for {key}, used by {', '.join(using_skills)}"
                )

    if problems:
        for problem in problems:
            print(f"FAIL {problem}")
        sys.exit(1)

    return skills, wrap_map


def resolve_repo_target(from_rel: str, href: str) -> str | None:
    """Resolve a markdown link href relative to from_rel against ROOT if target exists."""
    target = re.split(r"[#?]", href, maxsplit=1)[0]
    if not target or URI_SCHEME_RE.match(target):
        return None
    from_dir = posixpath.dirname(from_rel)
    joined = posixpath.normpath(posixpath.join(from_dir, target))
    if joined == "." or joined.startswith(".."):
        return None
    if (ROOT / joined).exists():
        return joined
    return None


def tree_has_path(files: dict[str, FileEntry], rel_path: str) -> bool:
    """Return True if rel_path is a file or directory present inside files."""
    if rel_path in files:
        return True
    prefix = f"{rel_path}/"
    return any(k.startswith(prefix) for k in files)


def build_base_files(adapter_rel: str) -> dict[str, FileEntry]:
    """Copy common pstack files for a harness tree."""
    files: dict[str, FileEntry] = {}
    for directory in (SKILLS_DIR, AGENTS_DIR, GUIDE_DIR):
        for path in walk_files(directory):
            files[path.relative_to(ROOT).as_posix()] = read_entry(path)

    for rel in (adapter_rel, "docs/TEAM_WORKFLOW.md", "README.md", "LICENSE"):
        src = ROOT / rel
        if src.is_file():
            files[rel] = read_entry(src)
    return files


def extract_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML frontmatter key/value pairs (including multiline scalars) and body."""
    match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$", text)
    if not match:
        return {}, text
    fm_str, body = match.group(1), match.group(2)
    fm: dict[str, str] = {}
    last_key: str | None = None
    for raw_line in fm_str.splitlines():
        line = raw_line.rstrip("\r")
        if ":" in line and not line[0].isspace():
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            fm[key] = "" if re.match(r"^(?:>[+-]?|\|[+-]?)$", value) else value
            last_key = key
        elif last_key is not None and line.strip():
            fm[last_key] = f"{fm[last_key]} {line.strip()}".strip()
    for key, val in fm.items():
        if len(val) >= 2 and val[0] == val[-1] and val[0] in {"'", '"'}:
            fm[key] = val[1:-1]
    return fm, body


def render_opencode_agent(raw_md: str) -> str:
    """Emit OpenCode-compatible subagent markdown (description + mode: subagent only)."""
    fm, body = extract_frontmatter(raw_md)
    desc = fm.get("description", "pstack subagent")
    return f"---\ndescription: {json.dumps(desc)}\nmode: subagent\n---\n\n{body.lstrip()}"


def render_opencode_command(skill_name: str, description: str) -> str:
    """Emit an OpenCode slash command wrapper for a pstack skill."""
    desc = description or f"Run pstack {skill_name} skill"
    return (
        f"---\n"
        f"description: {json.dumps(desc)}\n"
        f"---\n"
        f"Load the `{skill_name}` skill using OpenCode's `skill` tool "
        f"(or read `~/.local/share/pstack/opencode/skills/{skill_name}/SKILL.md`) "
        f"and read `~/.local/share/pstack/opencode/docs/harness/opencode.md` once per session before following it.\n\n"
        f"Apply it to this request:\n"
        f"$ARGUMENTS\n"
    )


def inject_adapter_pointer(
    files: dict[str, FileEntry],
    skills: list[str],
    wrap_map: dict[str, bool],
    line: str,
) -> None:
    """Insert an adapter read instruction right after H1 in skills that use Cursor terms."""
    for skill in skills:
        if not wrap_map.get(skill):
            continue
        rel = f"skills/{skill}/SKILL.md"
        text = files[rel].data.decode("utf-8")
        updated = H1_RE.sub(rf"\1\n\n{line}\n\n", text, count=1)
        files[rel] = FileEntry(data=updated.encode("utf-8"), executable=files[rel].executable)


def rewrite_and_check_links(
    files: dict[str, FileEntry],
    tree_label: str,
    dangling: list[str],
) -> None:
    """Rewrite excluded relative links to GitHub URLs and detect dangling internal links."""
    for rel, entry in list(files.items()):
        if not rel.endswith(".md"):
            continue
        text = entry.data.decode("utf-8")

        def replace_link(match: re.Match[str]) -> str:
            href = match.group(1)
            target = resolve_repo_target(rel, href)
            if not target or tree_has_path(files, target):
                return match.group(0)
            kind = "tree" if (ROOT / target).is_dir() else "blob"
            suffix_idx = re.search(r"[#?]|$", href).start()
            return f"]({GITHUB_BASE}/{kind}/main/{target}{href[suffix_idx:]})"

        new_text = LINK_RE.sub(replace_link, text)
        files[rel] = FileEntry(data=new_text.encode("utf-8"), executable=entry.executable)

        for match in LINK_RE.finditer(new_text):
            href = match.group(1)
            target = resolve_repo_target(rel, href)
            if target and not tree_has_path(files, target):
                dangling.append(
                    f"harness/{tree_label}/{rel} links to {href}, which is not in the tree"
                )


def render_all() -> tuple[dict[str, FileEntry], dict[str, int]]:
    """Render all harness trees into a single relative-path -> FileEntry map under harness/."""
    skills, wrap_map = validate_skills()
    dangling: list[str] = []
    rendered: dict[str, FileEntry] = {
        "README.md": FileEntry(data=HARNESS_README.encode("utf-8")),
    }

    # 1. Antigravity: harness/antigravity/pstack/
    ag_files = build_base_files(ADAPTERS["antigravity"])
    ag_files["plugin.json"] = read_entry(ROOT / "plugin.json")
    ag_files["rules/AGENTS.md"] = FileEntry(data=ANTIGRAVITY_BOOTSTRAP.encode("utf-8"))
    inject_adapter_pointer(
        ag_files,
        skills,
        wrap_map,
        "In Antigravity, read [the Antigravity adapter](../../docs/harness/antigravity.md) once per session before you follow this skill. It maps the Cursor names in pstack skills to Antigravity.",
    )
    rewrite_and_check_links(ag_files, "antigravity/pstack", dangling)
    for rel, entry in ag_files.items():
        rendered[f"antigravity/pstack/{rel}"] = entry

    # 2. Claude Code: harness/claude-code/
    cc_files = build_base_files(ADAPTERS["claude-code"])
    cc_files["plugin.json"] = read_entry(ROOT / "plugin.json")
    cc_files[".claude-plugin/plugin.json"] = read_entry(ROOT / "plugin.json")
    inject_adapter_pointer(
        cc_files,
        skills,
        wrap_map,
        "In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) (or `~/.local/share/pstack/claude-code/docs/harness/claude-code.md` if symlinked) once per session before you follow this skill. It maps the Cursor names in pstack skills to Claude Code.",
    )
    rewrite_and_check_links(cc_files, "claude-code", dangling)
    for rel, entry in cc_files.items():
        rendered[f"claude-code/{rel}"] = entry

    # 3. OpenCode (v2+): harness/opencode/
    oc_files = build_base_files(ADAPTERS["opencode"])
    oc_files["AGENTS.md"] = FileEntry(data=OPENCODE_BOOTSTRAP.encode("utf-8"))
    for agent_path in walk_files(AGENTS_DIR):
        if agent_path.suffix == ".md":
            rel = agent_path.relative_to(ROOT).as_posix()
            oc_files[rel] = FileEntry(
                data=render_opencode_agent(agent_path.read_text(encoding="utf-8")).encode("utf-8")
            )
    for skill in skills:
        if skill.startswith("principle-"):
            continue
        skill_text = (SKILLS_DIR / skill / "SKILL.md").read_text(encoding="utf-8")
        fm, _ = extract_frontmatter(skill_text)
        oc_files[f"commands/{skill}.md"] = FileEntry(
            data=render_opencode_command(skill, fm.get("description", "")).encode("utf-8")
        )
    inject_adapter_pointer(
        oc_files,
        skills,
        wrap_map,
        "In OpenCode, read [the OpenCode adapter](../../docs/harness/opencode.md) (or `~/.local/share/pstack/opencode/docs/harness/opencode.md` if symlinked) once per session before you follow this skill. It maps the Cursor names in pstack skills to OpenCode.",
    )
    rewrite_and_check_links(oc_files, "opencode", dangling)
    for rel, entry in oc_files.items():
        rendered[f"opencode/{rel}"] = entry

    # 4. Generic (Codex CLI, Gemini CLI): harness/generic/
    gen_files = build_base_files(ADAPTERS["generic"])
    gen_files["AGENTS.md"] = FileEntry(data=GENERIC_BOOTSTRAP.encode("utf-8"))
    inject_adapter_pointer(
        gen_files,
        skills,
        wrap_map,
        "In Codex, Gemini CLI, or other portable harnesses, read [the generic harness adapter](../../docs/harness/generic.md) (or `~/.local/share/pstack/generic/docs/harness/generic.md` if symlinked) once per session before you follow this skill.",
    )
    rewrite_and_check_links(gen_files, "generic", dangling)
    for rel, entry in gen_files.items():
        rendered[f"generic/{rel}"] = entry

    if dangling:
        for item in dangling:
            print(f"FAIL {item}")
        sys.exit(1)

    stats = {
        "skills": len(skills),
        "wrapped": sum(1 for v in wrap_map.values() if v),
        "files": len(rendered),
    }
    return rendered, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and check pstack harness trees.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify that harness/ on disk matches the generated output.",
    )
    args = parser.parse_args()

    rendered, stats = render_all()

    if args.check:
        on_disk = {
            path.relative_to(HARNESS_DIR).as_posix(): read_entry(path)
            for path in walk_files(HARNESS_DIR)
        }
        drifted = [
            rel
            for rel in sorted(set(rendered) | set(on_disk))
            if rel not in rendered
            or rel not in on_disk
            or rendered[rel].data != on_disk[rel].data
            or rendered[rel].executable != on_disk[rel].executable
        ]
        if drifted:
            for rel in drifted[:20]:
                print(f"harness/{rel}")
            print(f"harness/ is out of date ({len(drifted)} files). Run `{BUILD_CMD}` and commit.")
            return 1
        print("harness/ is up to date.")
        return 0

    if HARNESS_DIR.exists():
        shutil.rmtree(HARNESS_DIR)
    for rel, entry in rendered.items():
        dest = HARNESS_DIR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(entry.data)
        dest.chmod(0o755 if entry.executable else 0o644)

    print(
        f"Built {stats['skills']} skills ({stats['wrapped']} with adapter pointers), "
        f"{stats['files']} total files across antigravity, claude-code, opencode, and generic."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
