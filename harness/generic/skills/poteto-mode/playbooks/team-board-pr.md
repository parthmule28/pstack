### Team board PR

Collaborating across two or more developers on a shared GitHub repository with a Project board and pull requests.

#### Phase 1 — Sync and claim

1. Fetch and update `main`: `git fetch origin && git status -sb`.
2. Inspect active teammate work before touching files to prevent merge conflicts and duplicate work:
   - `gh pr list --state open --json number,title,author,headRefName,files`
   - Read `.pstack/team.json` if present to get `projectNumber`, `projectOwner`, `defaultBranch`, and `teammates`.
3. Inspect the board or issue queue:
   - If `gh auth status` includes `project` scope and `projectNumber` is configured, run `gh project item-list <projectNumber> --owner <projectOwner> --format json`.
   - Always check open issues with `gh issue list --state open --json number,title,assignees,labels`.
4. Claim an unassigned `Ready` issue (or create one first if none exists):
   - `gh issue edit <n> --add-assignee @me --remove-label status:ready --add-label status:in-progress`
   - Move the board card to `In Progress` when `project` scope is available.
5. Cut a clean branch (or worktree) off `origin/main`: `<type>/<issue>-<slug>` (e.g. `feat/12-auth-flow`, `fix/18-scroll-drift`). Never commit directly to `main`.

#### Phase 2 — Build and verify with pstack

6. Route the implementation to the matching pstack playbook (`feature`, `bug-fix`, or `refactoring`) and complete its verification steps.
7. Stay scoped to the claimed issue. If you uncover unrelated bugs or follow-up work—especially near files a teammate's open PR touches—file a new GitHub issue (`gh issue create`) instead of expanding your PR's diff.
8. Before pushing, run the project's test suite/checks, apply **prove-it-works** against the real artifact, run **no-comments** (`comment-sicko` pass on your diff), and run **unslop** on prose and PR text.

#### Phase 3 — Open board-linked PR

9. Push the branch: `git push -u origin <branch>`.
10. Open a PR linking the issue so merging closes it automatically:
    - Run `gh pr create` with `Closes #<issue>`, `## Why`, `## What changed`, `## Proof` (exact commands + observed output), and `## Reviewer notes` (calling out any API, schema, or shared-file changes affecting your teammate).
11. Request review from your teammate (`gh pr edit <pr> --add-reviewer <teammate>`) and update labels/board state (`status:in-progress` -> `status:in-review`, card -> `In Review`).

#### Phase 4 — Review, merge, and clean up

12. When reviewing a teammate's PR, check out or inspect the diff (`gh pr view <n>`, `gh pr diff <n>`, or `gh pr checkout <n>`), run tests/verification locally, and submit a concise, evidence-backed review (`gh pr review <n> --approve` or `--request-changes`).
13. Address review comments with targeted, verifiable commits.
14. Once checks are green and review is approved, merge with the configured strategy (default squash):
    - `gh pr merge <n> --squash --delete-branch`
15. Confirm the linked issue closed and board card moved to `Done`, then switch back to `main` and pull (`git switch main && git pull --ff-only`).
