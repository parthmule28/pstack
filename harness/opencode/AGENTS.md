# pstack (OpenCode)

When a request uses `/poteto-mode`, `/setup-pstack`, `/team-workflow`, or any pstack skill or slash command:
1. Read `~/.local/share/pstack/opencode/docs/harness/opencode.md` once per session to map Cursor tool, subagent, model, and path names to OpenCode (`subagent`, `question`, `skill`, `shell`, `read`, `write`, `edit`, `patch`, `grep`, `glob`).
2. Check `~/.config/pstack/models.md` (or `.pstack/models.md` in the workspace) for per-role model overrides; default to `inherit-parent` (session model) when absent.
3. Custom subagents `poteto-agent` and `comment-sicko` are available via the `subagent` tool (`agent: "poteto-agent"` / `agent: "comment-sicko"`).
4. For multi-developer collaboration via GitHub Issues, Project boards, and PRs, follow `team-workflow` (`~/.local/share/pstack/opencode/docs/TEAM_WORKFLOW.md`).
