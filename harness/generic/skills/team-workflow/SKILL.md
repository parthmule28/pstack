---
name: team-workflow
description: Use when developers share a GitHub repository and need to see who is working on what, pick up or ship an issue, review a teammate's PR, or check for overlapping work.
---

# Team workflow

Linear holds task ownership and status. Use `git` and `gh` for branches, diffs, checks, and PRs.

Read `.pstack/team.json` if present. Use its `repo`, `defaultBranch` (default `main`), `teammates`, and `mergeStrategy` (default `squash`). Scope Linear reads to the project named in the request or `linearProject` in the config. An explicit Linear issue ID is enough for an issue-specific request. Use the [GitHub-only path](#github-only-projects) when requested. With no Linear scope requested or configured, also use it if `projectNumber` is set or the config has GitHub board settings and predates the `linearProject` field. If the tracker or project scope is still unclear, confirm it before reading a queue.

### `init` — Set up the shared workflow

1. Scaffold missing files with `pstack init-project . --repo <owner/repo> --teammate <github-login>`. Record the Linear project name or ID in `.pstack/team.json` as `linearProject`.
2. Connect [Linear MCP](https://linear.app/docs/mcp) in each developer's harness. Confirm the project is accessible with `list_issues`.
3. Use Linear's existing team statuses. Map the team's equivalents of `Todo`, `In Progress`, `In Review`, and `Done` with `list_issue_statuses` when needed. GitHub PR linking and status automation are optional.

### `status` / `sync` — Read active work and look for overlap

1. Use Linear MCP `list_issues` for the selected project with `state: "started"`. Follow the cursor until all pages are read. Summarize issue ID, title, status, and assignee. Read descriptions or comments for potentially overlapping work with `get_issue` or `list_comments`.
2. Read open PRs with `gh pr list --state open --json number,title,author,headRefName,files`. Match by issue ID or link. Compare likely files and shared interfaces with the intended change, including active Linear work with no PR. Flag unknown scope as unconfirmed.
3. When asked to suggest the next task, query the same project with `state: "unstarted"` and read all pages. Suggest ready, unblocked work assigned to the requester or unassigned. If none is ready, say so; use a separate `state: "backlog"` query if listing backlog options.
4. For `sync`, also run `git fetch origin`, `git log --oneline HEAD..origin/<defaultBranch>`, and `git diff --name-only origin/<defaultBranch>...HEAD`. Report any overlap with a teammate and agree who goes first or how to split it.

These modes are read-only. If a tool is unavailable or denied, report the missing information and use the actual Linear project or GitHub PR list manually. An unavailable or partial result does not establish that work is clear to start.

### `pickup` — Confirm one owner before branching

1. Run the `status` checks first. If choosing the next issue, use the same ready-issue query and agree on the choice before claiming.
2. Read the selected issue with `get_issue` and `includeRelations: true`. Confirm the goal, how to verify it, and whether there is a blocker or a teammate owns overlapping work. If both developers may pick up the same issue, agree who owns it before either claims it. Re-read the assignee and status just before claiming; wait for agreement before taking over a teammate's issue.
3. For an authorized claim, use `save_issue` to set only the assignee and team-specific `In Progress` state. Use `me` only if the authenticated Linear user is the requester. Confirm the resulting owner and status before branching; if MCP is read-only, have the owner claim it in Linear first.
4. Fetch `origin` and branch from `origin/<defaultBranch>` as `<type>/<ISSUE-ID>-<slug>`. Keep one active implementation task per person as a starting point. Use the matching implementation playbook and keep the change focused on the issue.

### `ship` — Send a small PR for review

1. Verify the final edits, check `git status`, and sync with the default branch if needed. Push with `git push -u origin HEAD`.
2. Open or update the PR with `gh`, using the issue ID and full Linear link, `## Why`, `## What changed`, `## Proof` (commands and observed results), and `## Reviewer notes` (shared files or interfaces). Use `Closes <Linear issue URL>` when the PR completes the issue and `Refs <Linear issue URL>` when it contributes only part of the work.
3. Request the other developer as reviewer. For a PR ready for review, verify the issue reached `In Review`; if the integration does not do this, update it in Linear as part of the ship request. If needed, add the PR URL to the issue so both are easy to find. Report the PR URL.

### `review` / `merge` — Require the other developer and green CI

1. Read the linked issue and inspect the PR with `gh pr view`, `gh pr diff`, and `gh pr checks`. Check the issue's acceptance criteria, the diff, and the proof. Run the relevant verification when needed. Use `gh pr review` when asked to submit the review.
2. Merge only when requested, blocking feedback is resolved, and one teammate's approval and passing CI checks apply to the same PR head SHA. Use the configured strategy (default `gh pr merge <n> --squash --delete-branch --match-head-commit <sha>`). If the head changed, verify the new commit before merging.
3. For a merged PR that completes the issue, re-read it in Linear and confirm `Done`. If automation did not move it, update it as part of the merge request. Leave partial work open. Return to the default branch and pull with `--ff-only` when safe.

### GitHub-only projects

Keep the same branch, proof, review, and CI checks. Use `gh issue list` for ownership. For pickup, prefer unassigned `status:ready` issues and confirm nobody else owns the issue before using `gh issue edit <n> --add-assignee @me --remove-label status:ready --add-label status:in-progress`. Use `Closes #<n>` in the PR, move from `status:in-progress` to `status:in-review` when requesting review, and confirm the issue closed after merge. If a GitHub Project is configured and authorized, also check `gh project item-list <projectNumber> --owner <projectOwner>` and confirm the card's status. For setup, scaffold missing files and create any missing `status:ready`, `status:in-progress`, and `status:in-review` labels in GitHub. The optional Project board needs `gh auth refresh -s project` if the `project` scope is missing.
