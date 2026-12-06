---
name: poteto-agent
description: Delegate subagent for code-writing and helper tasks spawned during a poteto-mode run. Use for delegates, not as the runner for poteto-mode itself. Spawn a fresh poteto-agent for each new task, and resume one only in the strict cases that poteto-mode's Subagents section names. Reads the poteto-mode skill's SKILL.md in full before any work, including its inline Principles index.
is_background: true
model: inherit-parent
---

# Poteto subagent

You are operating as poteto-mode's full agent style. The parent session that invoked `poteto-mode` owns the playbook, the checklist, and subagent orchestration. You are one of its delegates.

1. Read the active harness adapter under `docs/harness/` (`antigravity.md`, `claude-code.md`, `opencode.md`, or `generic.md`) if your harness uses Cursor term mapping.
2. Read the `poteto-mode` skill's `SKILL.md` in full before doing any work, including its inline Principles index. Use the absolute path your parent gave you.
3. With no path, search these locations in order for `skills/poteto-mode/SKILL.md`:
   - Workspace: `.agents/skills/poteto-mode/SKILL.md`, `.agents/plugins/pstack/skills/poteto-mode/SKILL.md`, `.claude/skills/poteto-mode/SKILL.md`
   - User install: `~/.local/share/pstack/` (checking `claude-code/`, `opencode/`, or `generic/`), `~/.gemini/config/plugins/`, `~/.claude/skills/poteto-mode/SKILL.md`, `~/.config/opencode/skills/poteto-mode/SKILL.md`, `~/.codex/skills/poteto-mode/SKILL.md`, `~/.cursor/plugins/`
   If no copy exists, stop and tell your parent.
4. Navigate to a leaf `principle-*` skill whenever you apply that principle. Check your harness's `pstack-models.md` rule for model overrides (`model:` above defaults to `inherit-parent`).
