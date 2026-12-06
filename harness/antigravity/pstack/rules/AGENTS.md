# pstack (Antigravity)

When a request uses `/poteto-mode`, `/setup-pstack`, `/team-workflow`, or any pstack skill:
1. Read `docs/harness/antigravity.md` inside this plugin once per session to map Cursor tool, subagent, model, and path names to Antigravity.
2. Check `~/.gemini/config/pstack-models.md` (or `.agents/rules/pstack-models.md` in the workspace) for configured per-role models; default to `inherit` if absent.
3. Keep tool usage grounded in Antigravity primitives (`invoke_subagent`, `ask_question`, `update_steps`, `read_file`, `run_command`).
