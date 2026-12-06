# Project Agent Guidelines (pstack Team Template)

This repository uses the **pstack** workflow (`poteto-mode` + `team-workflow`) across agent harnesses (Antigravity, Claude Code, Codex CLI, OpenCode, Gemini CLI).

## Team Rules

1. **Issue First**: Use Linear MCP to read the project's active issues and assignees. Check open teammate PRs with `gh`. Agree on shared-file or interface overlap before starting.
2. **Branch per Task**: Confirm the issue has one owner and is In Progress, then branch from the remote default branch as `<type>/<issue>-<short-slug>`.
3. **Keep Changes Focused**: Start with one active implementation task per developer and one focused change per PR.
4. **Verify Before PR**: Run the project's real tests/checks after your final edit and include the exact command + output under `## Proof` in the PR description.
5. **Review and Finish**: Link the issue in the PR. Merge with teammate approval and green CI. Confirm the completed issue moved to Done.

## Team Config

See `.pstack/team.json` for repository, `linearProject`, teammates, and merge strategy. If this project uses GitHub Issues, follow the GitHub-only path in the `team-workflow` skill instead.
