# pstack generated harness trees

This directory is generated from `skills/`, `agents/`, `docs/guide/`, `docs/harness/`, `docs/TEAM_WORKFLOW.md`, `README.md`, `LICENSE`, and `plugin.json`. Do not edit files here by hand.

Targets:
- `antigravity/pstack/` — Antigravity plugin bundle (register `harness/antigravity` in `plugins.json`).
- `claude-code/` — Claude Code plugin bundle (skills, agents, adapter).
- `opencode/` — OpenCode v2 bundle (skills, custom subagents, slash commands, adapter, `AGENTS.md`).
- `generic/` — Portable bundle for Codex CLI, Gemini CLI, and `AGENTS.md` harnesses.

After editing source files, rebuild and verify:
```bash
python3 scripts/build_harnesses.py
python3 scripts/build_harnesses.py --check
```
