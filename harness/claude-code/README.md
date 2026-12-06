# pstack

A **model- and harness-agnostic** workflow framework for **multi-developer team coordination** based on **pstack** (originally created by [Lauren Tan (`@poteto`)](https://x.com/poteto) at [Cursor](https://github.com/cursor/plugins/tree/main/pstack)).

> *"if you want to go fast, go deep first. pstack helps you write less, but higher quality code — rigorous agent workflows you can parallelize with confidence."*

This repository (`parthmule28/pstack`) is a standalone fork seeded from `cursor/plugins/pstack` (`v0.15.51`) with **no automatic syncing against upstream** (see [UPSTREAM.md](https://github.com/parthmule28/pstack/blob/main/UPSTREAM.md)). It packages pstack for **Antigravity**, **Claude Code**, **Codex CLI**, **OpenCode**, and **Gemini CLI**, alongside playbooks and templates for collaborating via **GitHub Project boards and Pull Requests**.

---

## Quickstart

Clone once and link your local clone into your detected agent harnesses:

```bash
git clone https://github.com/parthmule28/pstack.git
cd pstack
./bin/pstack install --harness all --scope user
```

Or target a specific harness:

```bash
./bin/pstack install --harness antigravity --scope user
./bin/pstack install --harness claude-code --scope user
./bin/pstack install --harness opencode --scope user     # skills, custom subagents, slash commands, AGENTS.md
./bin/pstack install --harness codex --scope user
./bin/pstack install --harness gemini --scope user
```

You can also install per-project (`.agents/` or `.claude/`):

```bash
./bin/pstack install --harness antigravity --scope project --project /path/to/repo
```

---

## Pulling Team Updates

`bin/pstack install` points your harnesses at the generated `harness/` trees inside your local clone (via `plugins.json` or symlinks). When you or your teammates push workflow changes to `parthmule28/pstack`, pull and refresh your local links with:

```bash
./bin/pstack update          # git pull --ff-only from this repo + rebuild harness/ + refresh symlinks
./bin/pstack status          # inspect repo commit, harness build health, and linked targets
```

---

## Model Configuration

Run `/setup-pstack` in your harness, or copy [config/models.example.md](https://github.com/parthmule28/pstack/blob/main/config/models.example.md) to your harness's config path:

- **Antigravity**: `~/.gemini/config/pstack-models.md`
- **Claude Code**: `~/.claude/rules/pstack-models.md`
- **Codex / OpenCode / Gemini CLI**: `~/.config/pstack/models.md`

Setting a role to `inherit-parent` runs it on your active session model, keeping every skill portable across providers.

---

## Multi-Developer Project Board + PR Workflow

See [docs/TEAM_WORKFLOW.md](./docs/TEAM_WORKFLOW.md) for the full two-developer setup.

Scaffold a shared project repository in one command:

```bash
./bin/pstack init-project /path/to/your-project --repo owner/project --teammate friend-handle
```

Then use `/poteto-mode` with the **Team board PR** playbook ([skills/poteto-mode/playbooks/team-board-pr.md](./skills/poteto-mode/playbooks/team-board-pr.md)) or the **team-workflow** skill ([skills/team-workflow/SKILL.md](./skills/team-workflow/SKILL.md)) to:
- Check open teammate PRs before touching files
- Claim ready issues on the GitHub Project board
- Build & verify with pstack principles and TDD/verification skills
- Ship `Closes #<issue>` PRs with proof and review teammates' PRs via `gh`

---

## Architecture

- `skills/` — 61 modular pstack skills (including `poteto-mode`, `setup-pstack`, `team-workflow`, `arena`, `interrogate`, `swarm`, `tdd`, `unslop`, `no-comments`, and `principle-*`)
- `agents/` — `poteto-agent` and `comment-sicko` delegate definitions
- `docs/harness/` — Translation adapters for [Antigravity](https://github.com/parthmule28/pstack/blob/main/docs/harness/antigravity.md), [Claude Code](./docs/harness/claude-code.md), [OpenCode](https://github.com/parthmule28/pstack/blob/main/docs/harness/opencode.md), and [Generic / Codex / Gemini CLI](https://github.com/parthmule28/pstack/blob/main/docs/harness/generic.md)
- `scripts/build_harnesses.py` — Zero-dependency Python builder & validator for `harness/`
- `bin/pstack` — Zero-dependency symlink-based harness installer, team updater, and project scaffolder
- `templates/project/` — Multi-dev `AGENTS.md`, `.pstack/team.json`, PR template, and issue form

After editing any skill, agent, or adapter:

```bash
python3 scripts/build_harnesses.py
python3 scripts/build_harnesses.py --check
python3 -m unittest discover -s tests -v
```

---

## License & Attribution

MIT License — see [LICENSE](./LICENSE) and [UPSTREAM.md](https://github.com/parthmule28/pstack/blob/main/UPSTREAM.md).
