---
description: "Bring a project's formal verification back in line with the code after the code changes: find the commits that touched verified code, update the model, harness, or properties to describe the code as it is now, rerun, and say whether each failure is drift in the verification or a bug in the code. Use for /maintain-formal-verification-skill, \\\"is the model still true to the code\\\", or after merges and refactors that touched verified code without rechecking it."
---
Load the `maintain-formal-verification-skill` skill using OpenCode's `skill` tool (or read `~/.local/share/pstack/opencode/skills/maintain-formal-verification-skill/SKILL.md`) and read `~/.local/share/pstack/opencode/docs/harness/opencode.md` once per session before following it.

Apply it to this request:
$ARGUMENTS
