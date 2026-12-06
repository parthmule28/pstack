# pstack in Generic / Portable Harnesses (Codex CLI, OpenCode, Gemini CLI)

pstack skills use Cursor names. In portable Agent Skills / `AGENTS.md` harnesses (Codex CLI, OpenCode, Gemini CLI, and similar tools), read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder holding `skills/` and `docs/` (for example `~/.local/share/pstack/generic`). If a Cursor field is unsupported by your harness, drop it and note why.

## Tools

| Cursor | Portable Harness (Codex / OpenCode / Gemini CLI) |
| --- | --- |
| `Task` | Use your harness's native subagent/delegation tool if available. If your harness is single-agent, execute the delegated subtask sequentially in a clean scoped step and summarize back, noting `Sequential fallback (single-agent harness)`. |
| `AskQuestion` | Use your harness's question prompt tool if available; otherwise ask concisely in plain text (only when blocked or irreversible). |
| Open a todolist, or copy steps into the todolist tool | Maintain a structured markdown checklist in your reply (or scratch task list if supported) and update status at each phase. |
| Run another pstack skill (`/name` or "the **name** skill") | Read `<pstack>/skills/<name>/SKILL.md` (or `~/.local/share/pstack/generic/skills/<name>/SKILL.md`) and follow it. |
| `Grep`, `Glob` | Use native search/glob tools or shell `rg` / `find`. |

## Subagent fields

| Cursor | Portable Harness |
| --- | --- |
| `subagent_type: generalPurpose` | Default coding agent / session worker. |
| `poteto-agent`, `comment-sicko` | Pass `<pstack>/agents/poteto-agent.md` (or `comment-sicko.md`) and `<pstack>/skills/poteto-mode/SKILL.md` as the first files for the worker/step to read. |
| `readonly: true` | Use a read-only / explore subagent if supported, or enforce read-only behavior ("do not edit files") and verify `git status` afterward. |
| `readonly: false` | Standard read/write worker. |
| `environment: "cloud"` | Use git worktrees (`git worktree add`) if parallelizing local branches, or work on a dedicated branch. |
| `environment: "local"` | Current workspace. |
| `cloud_base_branch: <b>` | Base the branch/worktree off `<b>`. |
| `run_in_background: true` | Omit if synchronous or handled automatically by your subagent tool. |
| `resume` | Resume the subagent session if supported, otherwise start a fresh worker with the prior summary. |
| `file_attachments` | List the file paths in the task prompt. |

## Models

| Cursor | Portable Harness |
| --- | --- |
| `claude-*`, `grok-*`, `gpt-*`, `gemini-*` | Check `~/.config/pstack/models.md` (or `.pstack/models.md`). If the harness supports per-agent model selection, map to the configured model ID for that role; otherwise omit model switching (`inherit-parent`) and run on the active session model. |
| Abstract tiers (`frontier-code`, `frontier-judgment`, `fast-worker`, `review-panel`) | Resolve via `~/.config/pstack/models.md`. On single-model harnesses, run `review-panel` roles as separate passes with distinct adversarial lenses (correctness/bugs, simplicity/design, edge-cases/security). |
| `auto` or `inherit-parent` | Use the active session model. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.config/pstack/models.md` (user) or `.pstack/models.md` (project). |

## setup-pstack

In Codex CLI, OpenCode, or Gemini CLI, `setup-pstack` writes `~/.config/pstack/models.md`:

- **Detect**: Ask or detect which models/CLI providers are configured in the active harness. Default every role to `inherit-parent` if model switching is not supported.
- **Write**: Write `~/.config/pstack/models.md` with `# defaults: 3`, `# budget: ...`, and one line per role.

## Paths

| Cursor | Portable Harness |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.agents/skills/` (project), `~/.codex/skills/` (Codex), `~/.config/opencode/skills/` (OpenCode), `~/.gemini/skills/` (Gemini CLI) |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.local/share/pstack/generic/` |
| `.cursor/rules/*.mdc`, always-applied rules | `AGENTS.md` (project root) or harness-specific instruction file (`GEMINI.md` for Gemini CLI). |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` or `https://github.com/parthmule28/pstack/blob/main/<path>` | `<pstack>/<path>` (`~/.local/share/pstack/generic/<path>`) when present locally. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | Use the active harness's session history folder if available; if unavailable, skip transcript mining with a note or ask the user to paste relevant excerpts. |

## Cursor-only features

Portable harnesses have no Cursor Automations, Bugbot, Cursor cloud agents, or Cursor built-in PR tool. When a step needs one, output one line: `Skipped in <harness>: <step>. <reason>.` and continue.

| Cursor | Portable Harness |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line above. |
| Bugbot | Triage PR review comments with `gh`; skip steps that start or configure Bugbot itself. |
| Cursor cloud agents | Map `environment: "cloud"` to a git worktree/branch; skip Cursor Cloud dashboard steps. |
| A built-in PR tool | Use `gh` CLI (`gh pr create`, `gh pr view`, `gh pr checks`, `gh pr merge`, `gh issue ...`). |
