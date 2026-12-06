# pstack in Antigravity

pstack skills use Cursor names. In Antigravity, read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder that holds `skills/` and `docs/` (for example `<repo>/harness/antigravity/pstack`). If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

## Tools

| Cursor | Antigravity |
| --- | --- |
| `Task` | `invoke_subagent` (or `define_subagent` first when creating a reusable specialized type; `run_workflow` for large multi-agent fan-outs or staged Python pipelines). |
| `AskQuestion` | `ask_question` for multiple-choice clarifications; ask in plain text for trivial yes/no questions. |
| Open a todolist, or copy steps into the todolist tool | `update_steps` (3–12 imperative steps). Update it in parallel with the first tool call of each step, and mark all done at the end. |
| Run another pstack skill (`/name` or "the **name** skill") | `read_file` `<pstack>/skills/<name>/SKILL.md` and follow it. |
| `Grep`, `Glob` | `run_command` with `rg` / `find` (or workspace search tools when available). |

## Subagent fields

| Cursor | Antigravity |
| --- | --- |
| `subagent_type: generalPurpose` | `TypeName: "self"` (or `TypeName: "research"` when read-only). |
| `poteto-agent`, `comment-sicko` | Invoke `TypeName: "self"` (or define via `define_subagent`) and start `Prompt` with instructions to read `<pstack>/agents/poteto-agent.md` (or `comment-sicko.md`) and `<pstack>/skills/poteto-mode/SKILL.md`. |
| `readonly: true` | `TypeName: "research"` (read-only sandbox, no network or edits). Also state "do not edit files" in `Prompt`. |
| `readonly: false` | `TypeName: "self"`. |
| `environment: "cloud"` | `Workspace: "branch"` (isolated clone) or `Workspace: "share"` (isolated working copy sharing repo storage). |
| `environment: "local"` | `Workspace: "inherit"` (default). |
| `cloud_base_branch: <b>` | Use `Workspace: "branch"` and instruct the subagent in `Prompt` to check out `<b>` first. |
| `run_in_background: true` | Omit. `invoke_subagent` runs asynchronously in the background by default and wakes you via message when finished. |
| `resume` | Call `send_message` using the existing subagent's `conversationId`, or spawn a fresh subagent with prior context pasted into `Prompt`. |
| `file_attachments` | List the absolute file paths in `Prompt`. |

## Models

Antigravity's `invoke_subagent` accepts `Model` values `"inherit"`, `"pro"`, `"flash"`, and `"flash_lite"`.

| Cursor | Antigravity |
| --- | --- |
| `claude-*`, `grok-*`, `gpt-*`, `gemini-*` | Map via `~/.gemini/config/pstack-models.md` (or `.agents/rules/pstack-models.md`). Without a rule, pass `Model: "inherit"` (or `"pro"` for frontier/judgment roles, `"flash"` for fast mechanical workers) and note if the exact upstream vendor differs. |
| Abstract tiers (`frontier-code`, `frontier-judgment`, `fast-worker`, `review-panel`) | Map `frontier-code` / `frontier-judgment` to `"inherit"` or `"pro"`, `fast-worker` to `"flash"`, and `review-panel` to configured panel runners or parallel `"inherit"` / `"pro"` / `"flash"` agents with distinct adversarial lenses. |
| `auto` or `inherit-parent` | `Model: "inherit"` (or omit `Model`). |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.gemini/config/pstack-models.md` (global) or `.agents/rules/pstack-models.md` (project). Read the file if not already in context. |

## setup-pstack

In Antigravity, `setup-pstack` writes `~/.gemini/config/pstack-models.md` (or `.agents/rules/pstack-models.md` for project scope):

- **Detect**: Valid `invoke_subagent` `Model` values are `inherit`, `pro`, `flash`, `flash_lite`. Use `inherit` as the safe default across models, or `pro` / `flash` where tiering is desired.
- **Write**: Write `~/.gemini/config/pstack-models.md` with `# defaults: 3`, `# budget: ...`, and one line per role. Do not rely on Cursor `.mdc` frontmatter.

## Paths

| Cursor | Antigravity |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.agents/skills/`, `~/.gemini/config/skills/` |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.gemini/config/plugins/` (or registered via `~/.gemini/config/plugins.json`), `plugin.json` |
| `.cursor/rules/*.mdc`, always-applied rules | `AGENTS.md`, `GEMINI.md`, or `.agents/rules/*.md` |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` or `https://github.com/parthmule28/pstack/blob/main/<path>` | `<pstack>/<path>` when that file exists locally. Never fetch files already present locally. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` (start with compact `transcript.jsonl`, read `transcript_full.jsonl` lines only if `truncated_fields` is present). |

## Cursor-only features

Antigravity has no Cursor Automations, Bugbot, Cursor cloud agents, or Cursor built-in PR tool. When a step needs one, write one line in your reply: `Skipped in Antigravity: <step>. <reason>.`, then continue to the next step without stopping. Leave a placeholder if a later step references an omitted URL or secret.

| Cursor | Antigravity |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line above. |
| Bugbot | GitHub PR comments from bots are ordinary PR review threads; inspect and triage them using `gh`. Skip steps that start, wait for, or configure Bugbot itself. |
| Cursor cloud agents | `environment: "cloud"` maps to `Workspace: "branch"` or `"share"`. Skip dashboard/remote-machine steps specific to Cursor Cloud. |
| A built-in PR tool | Use `gh` (`gh pr create`, `gh pr view`, `gh pr checks`, `gh pr merge`, `gh issue ...`). That is not a skip, so write no skip line. |
