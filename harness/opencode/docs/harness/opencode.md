# pstack in OpenCode

pstack skills use Cursor names. In OpenCode (v2+), read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder holding `skills/` and `docs/` (`~/.local/share/pstack/opencode` when installed at user scope). If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

## Tools

| Cursor | OpenCode |
| --- | --- |
| `Task` | `subagent` tool (`agent: "general"`, `agent: "explore"`, `agent: "poteto-agent"`, `agent: "comment-sicko"`). In OpenCode v1, use `task`. |
| `AskQuestion` | `question` tool in interactive TUI sessions; ask concisely in plain text in headless `opencode run`. |
| Open a todolist, or copy steps into the todolist tool | OpenCode v2 has no built-in todo tool (v1 used `todowrite`). Track steps in a markdown checklist in your reply or the session plan file. |
| Run another pstack skill (`/name` or "the **name** skill") | Use OpenCode's native `skill` tool with the bare skill name (e.g., `poteto-mode`, `team-workflow`, `tdd`), or `read` `~/.local/share/pstack/opencode/skills/<name>/SKILL.md`. |
| `Grep`, `Glob` | `grep` and `glob` tools; use `shell` for commands and `read`, `write`, `edit`, `patch` for file operations. |

## Subagent fields

| Cursor | OpenCode |
| --- | --- |
| `subagent_type: generalPurpose` | `agent: "general"` (or primary `build` agent). |
| `poteto-agent`, `comment-sicko` | Custom subagents installed at `~/.config/opencode/agents/poteto-agent.md` and `~/.config/opencode/agents/comment-sicko.md` (`mode: subagent`). |
| `readonly: true` | `agent: "explore"` (built-in read-only codebase explorer). Also include "do not edit files" in the prompt and check `git status` afterward. |
| `readonly: false` | `agent: "general"` or `agent: "poteto-agent"`. |
| `environment: "cloud"` | Create an isolated git worktree (`git worktree add`) or dedicated branch. |
| `environment: "local"` | Current workspace. |
| `cloud_base_branch: <b>` | Base the worktree or branch off `<b>`. |
| `run_in_background: true` | Omit (handled automatically by OpenCode `subagent` execution). |
| `resume` | Pass `sessionID` to `subagent` if resuming the child session, or spawn a fresh subagent with prior context pasted into the prompt. |
| `file_attachments` | List the absolute file paths in the prompt. |

## Models

| Cursor | OpenCode |
| --- | --- |
| `claude-*`, `grok-*`, `gpt-*`, `gemini-*` | Check `~/.config/pstack/models.md` (or `.pstack/models.md`). Map to OpenCode `provider/model` IDs listed by `opencode models` (e.g., `claude-agent/opus`, `claude-agent/sonnet`, `claude-agent/fable`, `openai/gpt-6.2-sol`) when overriding, or use `inherit-parent` to run on the active session model. |
| Abstract tiers (`frontier-code`, `frontier-judgment`, `fast-worker`, `review-panel`) | Resolve via `~/.config/pstack/models.md`. When using `inherit-parent`, run `review-panel` passes with distinct adversarial lenses (correctness/bugs, simplicity/design, edge-cases/security). |
| `auto` or `inherit-parent` | Omit model override so the agent runs on the active session model. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.config/pstack/models.md` (user) or `.pstack/models.md` (project). |

## setup-pstack

In OpenCode, `setup-pstack` writes `~/.config/pstack/models.md`:

- **Detect**: Run `opencode models` (or inspect configured providers in `~/.config/opencode/opencode.json`) to enumerate available `provider/model` IDs, or default roles to `inherit-parent`.
- **Write**: Write `~/.config/pstack/models.md` with `# defaults: 3`, `# budget: ...`, and one line per role.

## Paths

| Cursor | OpenCode |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.opencode/skills/`, `~/.config/opencode/skills/` |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.local/share/pstack/opencode/` (agents in `~/.config/opencode/agents/`, commands in `~/.config/opencode/commands/`) |
| `.cursor/rules/*.mdc`, always-applied rules | `~/.config/opencode/AGENTS.md` (global) and `AGENTS.md` (project root). |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` or `https://github.com/parthmule28/pstack/blob/main/<path>` | `<pstack>/<path>` (`~/.local/share/pstack/opencode/<path>`) when present locally. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | OpenCode session storage (`opencode session` CLI or `~/.local/share/opencode/opencode.db`). If unavailable, ask the user or skip transcript mining with a note. |

## Cursor-only features

OpenCode has no Cursor Automations, Bugbot, Cursor cloud agents, or Cursor built-in PR tool. When a step needs one, output one line: `Skipped in OpenCode: <step>. <reason>.` and continue.

| Cursor | OpenCode |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line above. |
| Bugbot | Triage PR review comments with `gh`; skip steps that start or configure Bugbot itself. |
| Cursor cloud agents | Map `environment: "cloud"` to a git worktree/branch; skip Cursor Cloud dashboard steps. |
| A built-in PR tool | Use `gh` CLI (`gh pr create`, `gh pr view`, `gh pr checks`, `gh pr merge`, `gh issue ...`). |
