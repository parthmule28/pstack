# Team Workflow Guide (pstack + GitHub Project Board + PRs)

This guide explains how two or more developers can share this `pstack` framework across different AI coding harnesses (Antigravity, Claude Code, Codex CLI, OpenCode, Gemini CLI) and collaborate on a project using a GitHub Project board and Pull Requests.

---

## 1. Install `pstack` Locally (Each Developer)

Clone the repository once on each machine:

```bash
git clone https://github.com/parthmule28/pstack.git ~/Desktop/Code/pstack
cd ~/Desktop/Code/pstack
./bin/pstack install --harness all --scope user
```

Or install for a specific harness:

```bash
./bin/pstack install --harness antigravity --scope user
./bin/pstack install --harness claude-code --scope user
./bin/pstack install --harness opencode --scope user  # installs skills, subagents, slash commands, and AGENTS.md block
./bin/pstack install --harness codex --scope user
./bin/pstack install --harness gemini --scope user
```

Because `bin/pstack` symlinks directly to the generated `harness/` trees inside your local clone, edits in your clone are picked up without reinstalling.

### Pulling Updates from This Repo

Whenever either of you pushes workflow improvements to `parthmule28/pstack` (this repo, not upstream `cursor/plugins`), pull and refresh local links with one command:

```bash
./bin/pstack update
```

Check your local installation status at any time:

```bash
./bin/pstack status
```

---

## 2. Configure Models Once per Machine

Inside your agent harness, run `/setup-pstack` (or tell your agent: `Read skills/setup-pstack/SKILL.md and configure my pstack models`).

- **Antigravity**: writes `~/.gemini/config/pstack-models.md`
- **Claude Code**: writes `~/.claude/rules/pstack-models.md`
- **Codex / OpenCode / Gemini CLI**: writes `~/.config/pstack/models.md`

If you want a zero-config portable baseline across different models or harnesses, use `inherit-parent` (see [config/models.example.md](https://github.com/parthmule28/pstack/blob/main/config/models.example.md)).

---

## 3. Set Up a Shared Project + GitHub Project Board

Inside your shared project repository:

```bash
~/Desktop/Code/pstack/bin/pstack init-project /path/to/your-project \
  --repo owner/project-name \
  --teammate friend-github-username
```

This scaffolds:
- `AGENTS.md` (team workflow rules for all harnesses)
- `.pstack/team.json` (board number, teammates, default branch, merge strategy)
- `.github/PULL_REQUEST_TEMPLATE.md`
- `.github/ISSUE_TEMPLATE/task.yml`

### GitHub Project v2 Board Setup

1. Create a GitHub Project v2 board (either in GitHub UI or via `gh`).
2. **Important (`gh` auth scope):** Creating or editing GitHub Project v2 boards from the CLI requires the `project` OAuth scope. If `gh auth status` does not list `project`, run:
   ```bash
   gh auth refresh -s project
   ```
   (If you don't have `project` scope yet, you can still use GitHub Issues + `status:ready` / `status:in-progress` / `status:in-review` labels immediately.)
3. Put the board number into `.pstack/team.json` (`"projectNumber": 1`) and enable GitHub's built-in **Auto-add to project** / **Item closed -> Done** workflow on the board so merged PRs move cards to `Done` automatically.
4. Inside your agent session, invoke the **team-workflow** skill (`init` mode) to create the standard `status:*` and `type:*` labels on the repo.

---

## 4. Daily Collaboration Loop

Each developer works in their own harness using the same shared rhythm:

1. **Pick up a task (`team-workflow` pickup / `Team board PR` playbook):**
   - Ask your agent: *"Check open teammate PRs and the project board, pick up the next ready issue, and branch off main."*
   - The agent runs `gh pr list --state open --json number,title,author,headRefName,files` first so you don't collide on the same files, claims an unassigned issue (`gh issue edit <n> --add-assignee @me`), and cuts `<type>/<issue>-<slug>`.
2. **Build & verify (`poteto-mode`):**
   - Run `/poteto-mode` (or ask your agent to follow `poteto-mode` + the matching playbook: `feature`, `bug-fix`, `refactoring`).
   - Run real tests/verification after the final edit.
3. **Open a board-linked PR (`team-workflow` ship):**
   - Push the branch and open a PR containing `Closes #<issue>`, `## Why`, `## What changed`, `## Proof`, and `## Reviewer notes`.
   - Request your teammate as reviewer (`gh pr edit --add-reviewer <teammate>`).
4. **Review & merge (`team-workflow` review):**
   - Your teammate's agent inspects the PR (`gh pr checkout <n>`, runs tests locally, posts `gh pr review`).
   - Merge with `gh pr merge <n> --squash --delete-branch`, then switch back to `main` and pull.

---

## 5. Improving `pstack` Together

Treat `parthmule28/pstack` the same way:
- Branch off `main` in your `pstack` clone when adding a new skill, playbook, or harness adapter fix.
- Run `python3 scripts/build_harnesses.py` and `python3 -m unittest discover -s tests -v`.
- Open a PR on `parthmule28/pstack` (CI checks `scripts/build_harnesses.py --check` and the unit test suite automatically).
- Once merged, both of you run `./bin/pstack update` to pull the changes into your local clones and refresh symlinks.
