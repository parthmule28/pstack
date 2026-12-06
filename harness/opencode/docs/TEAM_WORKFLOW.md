# Two-developer workflow (pstack, Linear, and GitHub)

Use Linear to see who owns each task and what's in flight. Use GitHub for branches, pull requests, review, and CI. Each developer can use their own AI coding harness.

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

## 3. Connect the shared repository to its Linear project

Inside your shared project repository:

```bash
~/Desktop/Code/pstack/bin/pstack init-project /path/to/your-project \
  --repo owner/project-name \
  --teammate friend-github-username
```

1. In `.pstack/team.json`, set `linearProject` to the Linear project name or ID and check that `repo`, `defaultBranch`, and the GitHub usernames in `teammates` are correct. In an existing repository, also replace any GitHub-only rules in `AGENTS.md` and update the [PR template](https://github.com/parthmule28/pstack/blob/main/templates/project/.github/PULL_REQUEST_TEMPLATE.md) while preserving your project-specific instructions.
2. Each developer connects [Linear MCP](https://linear.app/docs/mcp) in their harness and signs in to GitHub CLI (`gh auth status`). In OpenCode v2, from the shared project's checkout, run `opencode mcp add linear --url https://mcp.linear.app/mcp`, then use `/mcps` to sign in. A read-only connection is enough for the status check; you can claim tasks and update statuses in Linear directly.
3. Start with the team's existing equivalents of **Todo → In Progress → In Review → Done**. [Linear's GitHub integration](https://linear.app/docs/github) can link PRs and automate these moves. Until that's configured, link the issue and PR manually and update the issue in Linear.

For a project that uses GitHub Issues, `team-workflow` also supports the GitHub-only path.

---

## 4. Daily checklist

Try: *“Run team-workflow status. Read active issues in our Linear project, list open GitHub PRs, and flag overlap with the issue I’m about to start.”* This check doesn’t claim or move issues. Use `pickup`, `ship`, or `review` for the next step.

- [ ] **Before starting:** Check current Linear assignees and open GitHub PRs. If shared files or interfaces overlap, agree who goes first or split the work before editing. Claim one issue, agree how to verify it, and branch from the current default branch.
- [ ] **Before review:** Keep the PR to one focused change, link the Linear issue, and include the tests run after the final edit and their results. Request your teammate's review and confirm the issue is In Review.
- [ ] **Before merging:** Confirm your teammate approved the current change, blocking feedback is resolved, and CI is green. Review each other's small PRs promptly so branches don't sit open.
- [ ] **After merging:** Confirm the completed issue is Done in Linear. Keep partial work open. Delete the merged branch and sync your default branch.

This checklist draws on [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow), [Google's guidance on small changes](https://google.github.io/eng-practices/review/developer/small-cls.html), and [DORA's guidance on short-lived branches and fast checks](https://dora.dev/capabilities/trunk-based-development/).

---

## 5. Improving `pstack` Together

Treat `parthmule28/pstack` the same way:
- Branch off `main` in your `pstack` clone when adding a new skill, playbook, or harness adapter fix.
- Run `python3 scripts/build_harnesses.py` and `python3 -m unittest discover -s tests -v`.
- Open a PR on `parthmule28/pstack` (CI checks `scripts/build_harnesses.py --check` and the unit test suite automatically).
- Once merged, both of you run `./bin/pstack update` to pull the changes into your local clones and refresh symlinks.
