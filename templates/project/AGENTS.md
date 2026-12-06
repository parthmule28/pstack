# Project Agent Guidelines (pstack Team Template)

This repository uses the **pstack** workflow (`poteto-mode` + `team-workflow`) across agent harnesses (Antigravity, Claude Code, Codex CLI, OpenCode, Gemini CLI).

## Team Rules

1. **Board & Issue First**: Every non-trivial change starts from a GitHub Issue (`gh issue list`). Claim an issue before branching (`status:in-progress`).
2. **Branch per Task**: Never commit directly to `main`. Branch from `origin/main` as `<type>/<issue>-<short-slug>`.
3. **Avoid Collisions**: Before editing shared modules, check open teammate PRs (`gh pr list --state open --json number,title,author,files`).
4. **Verify Before PR**: Run the project's real tests/checks after your final edit and include the exact command + output under `## Proof` in the PR description.
5. **Link Issues**: Include `Closes #<issue>` in every PR so the Project board transitions automatically on merge.

## Team Config

See `.pstack/team.json` for repository, Project board number, teammates, and merge strategy.
