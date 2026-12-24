# pstack in OpenCode

How to do what a skill asks in OpenCode 2. `<pstack>` is the folder that holds `skills/` and `docs/`. A user install has it at `~/.local/share/pstack/opencode`. In a project install, it is the parent of the folder that `.opencode/skills/pstack` points to.

| A skill says | In OpenCode |
| --- | --- |
| Use the **name** skill, or `/name` | `skill` with that ID, or read `<pstack>/skills/<name>/SKILL.md`. |
| Ask the developer | `question` in an interactive session. Plain text under `opencode run`. |
| Track steps | Keep a short checklist in your reply or the project record. There is no todo tool. |
| Give a subagent work | `subagent` with `agent: "general"`, `"poteto-agent"` or `"comment-sicko"`. It runs in the background and reports back. Pass its `sessionID` to continue it. |
| Use a read-only subagent | `general` with "do not edit files" in the prompt, then check `git status`. `explore` finds code from excerpts, so don't rely on it to explain or review. |
| Isolate a worker | Create a Git worktree at the commit it should start from and put the absolute path in its prompt. |
| Read a session | `<pstack>/skills/poteto-mode/scripts/sessions`. `OPENCODE_SESSION_ID` names the current one. |
| Check or open a PR | `gh pr view`, `gh pr checks` and, when authorized, `gh pr create`. Leave merging to the developer. |

## Models

Subagents use the session's model unless their role has an override. `inherit-parent` and `auto` mean no override, so leave `model` out. Other values are `provider/model` IDs from `opencode models`, with an optional `#variant` for reasoning effort. If a configured model is unavailable, use the session's model and say so.

## Where things live

| | One project | Every project |
| --- | --- | --- |
| Skills | `.agents/skills/`, which Antigravity also loads, or `.opencode/skills/` | `~/.agents/skills/` or `~/.config/opencode/skills/` |
| Instructions | `AGENTS.md` | `~/.config/opencode/AGENTS.md` |
| Model overrides | `.pstack/models.md` | `~/.config/pstack/models.md` |

`make-bot-ui` and `automations/benny` need Cursor services and don't run here.
