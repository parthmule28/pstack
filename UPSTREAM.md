# Upstream Attribution

This repository (`parthmule28/pstack`) is an independent standalone fork of **pstack**, originally created by **Lauren Tan** (`@poteto`) in [`cursor/plugins`](https://github.com/cursor/plugins/tree/main/pstack) under the MIT License.

- **Upstream Repository**: `https://github.com/cursor/plugins` (`pstack/`)
- **Seed Commit SHA**: `ab87fbc2134ca71833bfb23e44ac4cb398960053`
- **Upstream Version**: `0.15.51`
- **License**: MIT (see [LICENSE](./LICENSE))

## Divergence Notes

This fork supports OpenCode and Antigravity. Both load the same source tree. `bin/pstack update` follows this fork's reviewed `main` branch. Upstream changes are reviewed separately.

## Porting a change

Upstream skills are written for Cursor. Port the idea, and describe the action rather than one tool's name for it. Tool names belong in [`docs/harness/`](docs/harness/).

| Upstream | Here |
| --- | --- |
| `Task`, `subagent_type`, `readonly`, `run_in_background` | "A read-only subagent", "start all N subagents together" |
| `AskQuestion` | "Ask the developer" |
| "Open a todolist" | "Track the phases as steps" |
| `environment: "cloud"`, `cloud_base_branch` | A Git worktree at a named commit |
| `.cursor/skills/`, `~/.cursor/skills/` | `.agents/skills/`, `~/.agents/skills/` |
| `.cursor/rules/*.mdc` | `AGENTS.md` or `.agents/rules/` |
| `create-skill` | The [authoring playbook](skills/poteto-mode/playbooks/authoring-a-skill.md) |
| `agent-transcripts/`, `~/.cursor/projects/` | [`scripts/sessions`](skills/poteto-mode/scripts/sessions) |
| `pstack-models.mdc`, vendor model names | Role names from [`setup-pstack`](skills/setup-pstack/SKILL.md) |
| Bugbot | Review bots in general |
| Origin CLI, Graphite | `gh` |
| Cursor Automations, Grok Bot | Not ported |

Leave out changes that merge for the developer, require delegation or restore the retired team, statechart and formal-verification workflows.
