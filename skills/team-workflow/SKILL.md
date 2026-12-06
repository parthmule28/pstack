---
name: team-workflow
description: Coordinate multi-developer work on a shared repository using GitHub Issues, Project v2 boards, and Pull Requests via gh. Use for initializing team workflows, picking up board tasks without colliding with teammates, shipping board-linked PRs, reviewing teammate PRs, or syncing with main.
---

# Team workflow

Use this skill when two or more developers (each running their own AI coding agent harness) collaborate on a shared GitHub repository using issues, a Project board, and PRs.

Check `.pstack/team.json` at the repo root first if present. All remote operations use `gh` and `git`.

## Subcommands / Modes

Match the user's request to one of these five modes:

### 1. `init` — Initialize collaborative project setup

1. Ensure the repo has `.pstack/team.json`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/task.yml`, and a team workflow section in `AGENTS.md`. If missing, scaffold them from pstack's `templates/project/` (or run `pstack init-project .` if `pstack` CLI is available).
2. Create standard workflow labels idempotently via `gh label create <name> --color <hex> --force`:
   - `status:ready` (`0e8a16`)
   - `status:in-progress` (`fbca04`)
   - `status:in-review` (`1d76db`)
   - `priority:high` (`d93f0b`)
   - `type:feature` (`a2eeef`)
   - `type:bug` (`d73a4a`)
   - `type:chore` (`cfd3d7`)
3. Check whether `gh auth status` includes the `project` token scope:
   - **If `project` scope is present**: offer to create or link a GitHub Project v2 board (`gh project create --owner <owner> --title "<repo> Board"`) and record `projectNumber` and `projectOwner` in `.pstack/team.json`.
   - **If `project` scope is missing**: do NOT fail or hang. Print the exact one-time command for the user to run in their terminal:
     `gh auth refresh -s project`
     Continue with Issues + `status:*` labels so the team can start immediately, and link the Project board once they refresh auth (or create it in the GitHub UI and save `projectNumber` in `.pstack/team.json`).

### 2. `pickup` — Claim the next task without collisions

1. Run `git fetch origin`.
2. Inspect teammate PRs currently in flight so you do not touch the same files:
   `gh pr list --state open --json number,title,author,headRefName,files`
3. List unassigned open issues (`gh issue list --state open --json number,title,assignees,labels`), prioritizing `status:ready` and `priority:high`. If a GitHub Project board is configured and `project` scope is available, also check `gh project item-list <projectNumber> --owner <projectOwner>`.
4. Present the top 1–3 candidates and flag any overlap with open PR files.
5. Once chosen, claim the issue (`gh issue edit <n> --add-assignee @me --remove-label status:ready --add-label status:in-progress`), create branch `<type>/<n>-<slug>` from `origin/main`, and proceed with `poteto-mode` (`feature`, `bug-fix`, or `refactoring`).

### 3. `ship` — Open a board-linked PR

1. Confirm `git status` is clean, branch is rebased/up-to-date with `origin/main` if needed, and tests/verification pass after the final edit.
2. Push branch: `git push -u origin HEAD`.
3. Create PR with `gh pr create`:
   - Title: concise imperative summary referencing `#<issue>` if helpful.
   - Body: include `Closes #<issue>`, `## Why`, `## What changed`, `## Proof` (exact commands + output), and `## Reviewer notes` (explicitly noting shared interfaces or config changes).
4. Add teammate as reviewer from `.pstack/team.json` (`gh pr edit --add-reviewer <teammate>`), update issue labels (`status:in-progress` -> `status:in-review`), and report the PR URL.

### 4. `review` — Review a teammate's PR

1. List open PRs (`gh pr list --state open`).
2. Inspect the target PR (`gh pr view <n>`, `gh pr diff <n>`, `gh pr checks <n>`).
3. Check out the PR locally (`gh pr checkout <n>`) or run its verification commands directly and observe real test output.
4. Post a concise, concrete review (`gh pr review <n> --comment` / `--approve` / `--request-changes`). Switch back to your previous branch afterward.

### 5. `sync` — Check overlap and recent main changes

1. Run `git fetch origin`.
2. Show commits on `origin/main` since `HEAD` (`git log --oneline HEAD..origin/main`).
3. Compare files modified on the current branch (`git diff --name-only origin/main...HEAD`) against files touched by open teammate PRs (`gh pr list --state open --json number,title,author,files`). Warn loudly on any file overlap so the pair can coordinate early.
